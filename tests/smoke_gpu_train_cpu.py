"""Host smoke test of the T4 trainer's control flow, without a GPU.

    python tests/smoke_gpu_train_cpu.py

Two processes on the gloo backend run training/boop-2/gpu_train.py end to end (checks, calibration,
both phases, evaluation, checkpoints, then a resumed session) on a tiny stand-in model and random
token rows. Nothing here trains Boop 2: the model is 2 layers wide 64 on synthetic data, and the CUDA
queries are stubbed. It exists so that a Kaggle GPU session is never spent finding a plumbing bug.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "training/boop-2"))
sys.path.insert(0, str(ROOT / "src"))


def make_data(d):
    rng = np.random.default_rng(1)
    packed = {}
    specs = [("pretrain.train", 1000, False), ("sft.train", 300, True), ("sft.dev", 20, True),
             ("heldout.dev.a", 10, False), ("heldout.dev.b", 6, False)]
    for name, rows, with_mask in specs:
        tok = rng.integers(6, 300, (rows, 1025)).astype(np.uint16)
        seg = np.ones((rows, 1025), np.uint8)
        seg[:, 600:] = 2
        seg[::7, 900:] = 0
        np.save(d / f"{name}.tokens.npy", tok)
        np.save(d / f"{name}.seg.npy", seg)
        if with_mask:
            np.save(d / f"{name}.mask.npy", (rng.random((rows, 1025)) < 0.4).astype(np.uint8))
        packed[name] = {"rows": rows}
    man = {"tokenizer": {"sha256": "smoke"}, "packed": packed, "token_bytes": [1 + (i % 4) for i in range(300)]}
    (d / "manifest.json").write_text(json.dumps(man))
    (d / "SHA256SUMS.txt").write_text("smoke\n")


def stub_cuda(torch):
    class P:
        total_memory = 16 * 2 ** 30
    c = torch.cuda
    c.get_device_name = lambda *a: "Tesla T4"
    c.get_device_capability = lambda *a: (7, 5)
    c.get_device_properties = lambda *a: P()
    c.device_count = lambda: 2
    for f in ("synchronize", "reset_peak_memory_stats", "empty_cache", "set_device"):
        setattr(c, f, lambda *a, **k: None)
    c.mem_get_info = lambda *a: (8 * 2 ** 30, 16 * 2 ** 30)
    c.memory_allocated = c.max_memory_allocated = c.memory_reserved = lambda *a: 2 ** 30
    c.nccl.version = lambda: (0, 0, 0)


def worker(rank, data, out, plan_path, argv_extra, port):
    import torch
    import torch.distributed as dist
    stub_cuda(torch)
    os.environ.update(MASTER_ADDR="127.0.0.1", MASTER_PORT=str(port), RANK=str(rank), WORLD_SIZE="2", LOCAL_RANK=str(rank))
    torch.set_num_threads(2)
    from boop import model2
    model2.assert_design = lambda m: m.count_parameters()
    import gpu_train as GT

    class CpuG(GT.G):
        def __init__(self):
            self.torch, self.dist = torch, dist
            dist.init_process_group("gloo")
            self.rank, self.world, self.local = dist.get_rank(), dist.get_world_size(), rank
            self.device = torch.device("cpu")
            self.xm = None

        def wait(self):
            pass

    argv = ["--data", str(data), "--out", str(out), "--plan", str(plan_path), "--log-every", "2"] + argv_extra
    GT.main(argv, device_layer=CpuG)


def run(data, out, plan_path, extra, port):
    import torch.multiprocessing as mp
    mp.spawn(worker, args=(data, out, plan_path, extra, port), nprocs=2, join=True)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="boop2-smoke-"))
    data, out = tmp / "data", tmp / "out"
    data.mkdir()
    make_data(data)
    plan = json.loads((ROOT / "training/boop-2/plan.json").read_text())
    plan["model"].update(vocab=300, width=64, layers=2, heads=2, head_dim=32, ffn=128)
    plan["phases"][0]["warmup_updates"] = 2
    plan["phases"][1]["eval_every"] = 4
    plan["gpu"]["candidates"] = [[8, False], [16, False]]
    plan["eval"].update(heldout_rows_per_source=4, sft_dev_rows=8)
    plan_path = tmp / "plan.json"
    plan_path.write_text(json.dumps(plan))
    run(data, out, plan_path, [], 29511)
    rep = json.loads((out / "gpu-train_report.json").read_text())
    assert rep["ok"] and rep["finished"], rep.get("error")
    chk = rep["check"]
    assert chk["normalisation_rel_diff"] < 1e-4 and chk["corrupt_checkpoint_rejected"], chk
    assert len(rep["calibration"]) == 2 and all(c["ok"] for c in rep["calibration"]), rep["calibration"]
    c = rep["counters"]["by_phase"]
    assert c["pretrain"]["updates"] == 1000 // 128 and c["sft"]["updates"] == 300 * 3 // 96, c
    log = [json.loads(line) for line in (out / "train_log.jsonl").read_text().splitlines()]
    assert all(np.isfinite(r["loss"]) for r in log) and log[0]["loss"] > log[-1]["loss"] * 0.9, log
    evs = (out / "eval_log.jsonl").read_text().splitlines()
    assert evs and "bits_per_byte" in json.loads(evs[0])["heldout.dev.a"]
    assert sorted(p.name for p in (out / "checkpoints").glob("*.pt"))
    # a resumed session finds the final checkpoint, skips the heavy checks and finishes at once
    out2 = tmp / "out2"
    (tmp / "out2").mkdir()
    import shutil
    shutil.copytree(out / "checkpoints", out2 / "checkpoints")
    run(data, out2, plan_path, ["--skip-check", "--require-resume", "--mode", "eager"], 29512)
    rep2 = json.loads((out2 / "gpu-train_report.json").read_text())
    assert rep2["ok"] and rep2["resumed_from"] and rep2["finished"], rep2
    print("smoke ok:", json.dumps({"check_s": chk["seconds"], "loss_first": log[0]["loss"], "loss_last": log[-1]["loss"],
                                   "chosen": rep["chosen"], "resumed": rep2["resumed_from"]["progress"]}))


if __name__ == "__main__":
    main()
