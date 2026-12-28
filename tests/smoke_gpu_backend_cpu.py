"""Host smoke test of the GPU trainer's control flow, without a GPU and without training Boop.

    python tests/smoke_gpu_backend_cpu.py

Two processes on the gloo backend run training/gpu/train.py on a tiny stand-in model (2 layers, width
64, vocabulary 300) and random token rows, with the CUDA queries stubbed. It checks, in order:

1. --preflight-only runs every check and trains nothing;
2. a fresh run finishes both phases with evaluations, checkpoints and portable weights;
3. a second fresh start beside those checkpoints is refused; resuming a finished run is refused;
4. a run stopped by --max-updates and then resumed ends with weights identical to the uninterrupted run;
5. a phase forgetting guard stops the phase, after a reference evaluation, and keeps guard weights.

Nothing here trains Boop 2; it exists so that a Kaggle session is never spent finding a plumbing bug.
"""

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def make_data(d):
    rng = np.random.default_rng(1)
    packed = {}
    specs = [
        ("pretrain.train", 1000, False),
        ("sft.train", 300, True),
        ("sft.dev", 20, True),
        ("heldout.dev.a", 10, False),
        ("heldout.dev.b", 6, False),
    ]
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
    man = {
        "tokenizer": {
            "sha256": "smoke",
            "vocab_size": 300,
            "specials": [
                "<|pad|>",
                "<|endoftext|>",
                "<|system|>",
                "<|user|>",
                "<|assistant|>",
                "<|end|>",
            ],
        },
        "round_trip_ok": True,
        "packed": packed,
        "token_bytes": [1 + (i % 4) for i in range(300)],
    }
    (d / "manifest.json").write_text(json.dumps(man))
    (d / "SHA256SUMS.txt").write_text("".join(f"{sha(p)}  {p.name}\n" for p in sorted(d.iterdir())))
    return sha(d / "SHA256SUMS.txt")


def configs(tmp, sums_sha):
    m = json.loads((ROOT / "configs/models/boop-2.json").read_text())
    m["model"].update(vocab=300, width=64, layers=2, heads=2, head_dim=32, ffn=128)
    w, L, f, v = 64, 2, 128, 300
    m["model"]["parameters"] = v * w + L * (4 * w * w + 3 * w * f + 2 * w) + w
    m["tokenizer"] = {"vocab": 300, "sha256": "smoke"}
    m["data"]["sha256sums_sha256"] = sums_sha
    m["training"]["phases"][0]["warmup_updates"] = 2
    m["training"]["phases"][1]["eval_every"] = 4
    m["training"]["eval"].update(heldout_rows_per_source=4, sft_dev_rows=8)
    h = json.loads((ROOT / "configs/gpu/t4x2.json").read_text())
    h["candidates"] = [[8, False], [16, False]]
    h["min_free_gpu_bytes"] = h["min_host_ram_bytes"] = 1
    (tmp / "model.json").write_text(json.dumps(m))
    (tmp / "hw.json").write_text(json.dumps(h))
    return tmp / "model.json", tmp / "hw.json"


WORKER = r"""
import os, sys, json
from pathlib import Path
ROOT = Path(sys.argv[1]); rank = int(sys.argv[2]); port = sys.argv[3]; argv = json.loads(sys.argv[4])
sys.path[:0] = [str(ROOT), str(ROOT / "src"), str(ROOT / "tests")]
os.environ.update(MASTER_ADDR="127.0.0.1", MASTER_PORT=port, RANK=str(rank), WORLD_SIZE="2", LOCAL_RANK=str(rank))
import torch, torch.distributed as dist
torch.set_num_threads(2)
from smoke_gpu_backend_cpu import stub_cuda
stub_cuda(torch)
from training.gpu import backend as B, train as T

class CpuG(B.G):
    def __init__(self, plan):
        self.torch, self.dist, self.plan = torch, dist, plan
        dist.init_process_group("gloo")
        self.rank, self.world, self.local = dist.get_rank(), dist.get_world_size(), rank
        self.device = torch.device("cpu")
        self.engine_options = {"compiled": False}
    def wait(self):
        pass
try:
    T.main(argv, device_layer=CpuG)
except SystemExit as e:
    print("EXIT", e, flush=True)
    sys.exit(3)
"""


def stub_cuda(torch):
    class P:
        total_memory = 16 * 2**30

    c = torch.cuda
    c.get_device_name = lambda *a: "Tesla T4"
    c.get_device_capability = lambda *a: (7, 5)
    c.get_device_properties = lambda *a: P()
    c.device_count = lambda: 2
    for f in ("synchronize", "reset_peak_memory_stats", "empty_cache", "set_device"):
        setattr(c, f, lambda *a, **k: None)
    c.mem_get_info = lambda *a: (15 * 2**30, 16 * 2**30)
    c.memory_allocated = c.max_memory_allocated = c.memory_reserved = lambda *a: 2**30
    c.nccl.version = lambda: (0, 0, 0)
    torch.autocast = _cpu_autocast(torch.autocast)


def _cpu_autocast(real):
    def ac(device_type, *a, **k):  # CUDA autocast is unavailable here; the CPU path runs in float32
        return real("cpu", enabled=False) if device_type == "cuda" else real(device_type, *a, **k)

    return ac


PORT = [29600]


def run(argv, expect_ok=True):
    PORT[0] += 1
    w = Path(tempfile.mkdtemp()) / "w.py"
    w.write_text(WORKER)
    ps = [
        subprocess.Popen(
            [
                sys.executable,
                str(w),
                str(ROOT),
                str(r),
                str(PORT[0]),
                json.dumps([str(a) for a in argv]),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        for r in range(2)
    ]
    outs = [p.communicate(timeout=900)[0] for p in ps]
    ok = all(p.returncode == 0 for p in ps)
    if ok != expect_ok:
        print(outs[0][-4000:])
        raise AssertionError(
            f"expected ok={expect_ok}, got {[p.returncode for p in ps]} for {argv}"
        )
    return outs[0]


def final_weights(out):
    import torch

    p = next((Path(out) / "weights").glob("*-sft-end.pt"))
    return torch.load(p, weights_only=True)["model"]


def main():
    tmp = Path(tempfile.mkdtemp(prefix="boop-smoke-"))
    data = tmp / "data"
    data.mkdir()
    mcfg, hcfg = configs(tmp, make_data(data))
    base = [
        "--model",
        mcfg,
        "--hardware",
        hcfg,
        "--data",
        data,
        "--log-every",
        "2",
        "--resume-search",
    ]
    # 1. pre-flight only
    out0 = tmp / "pre"
    run(base + ["--out", out0, "--start", "fresh", "--preflight-only"])
    r0 = json.loads((out0 / "gpu_report.json").read_text())
    assert (
        r0["ok"]
        and r0["preflight"]["data"]["detail"]["files_hashed"] > 0
        and not (out0 / "checkpoints").exists()
    ), r0
    # 2. complete fresh run with calibration
    out1 = tmp / "full"
    run(base + ["--out", out1, "--start", "fresh", "--exec", "eager", "--batch", "8"])
    r1 = json.loads((out1 / "gpu_report.json").read_text())
    assert r1["ok"] and r1["finished"], r1.get("error")
    dc = r1["device_check"]
    assert dc["normalisation_rel_diff"] < 1e-4 and dc["corrupt_checkpoint_rejected"], dc
    c = r1["counters"]["by_phase"]
    assert c["pretrain"]["updates"] == 1000 // 128 and c["sft"]["updates"] == 300 * 3 // 96, c
    assert sorted(p.name for p in (out1 / "weights").glob("*.pt")) == [
        "boop-2-pretrain-end.pt",
        "boop-2-sft-end.pt",
    ]
    # 3. refusals
    o = run(base + ["--out", out1, "--start", "fresh"], expect_ok=False)
    assert "fresh start refused" in o, o[-2000:]
    o = run(base + ["--out", out1, "--start", "resume"], expect_ok=False)
    assert "already finished" in o, o[-2000:]
    # 4. interrupted after 3 updates, resumed: identical final weights
    out2 = tmp / "split"
    run(
        base
        + [
            "--out",
            out2,
            "--start",
            "fresh",
            "--exec",
            "eager",
            "--batch",
            "8",
            "--max-updates",
            "3",
            "--skip-device-check",
        ]
    )
    r2 = json.loads((out2 / "gpu_report.json").read_text())
    assert r2["stopped_because"] == "update budget" and not r2["finished"], r2
    run(
        base
        + [
            "--out",
            out2,
            "--start",
            "resume",
            "--exec",
            "eager",
            "--batch",
            "8",
            "--skip-device-check",
        ]
    )
    r3 = json.loads((out2 / "gpu_report.json").read_text())
    assert r3["finished"] and r3["resumed_from"]["progress"]["update"] == 3, r3
    a, b = final_weights(out1), final_weights(out2)
    same = all(np.array_equal(a[k].numpy(), b[k].numpy()) for k in a)
    assert same, "resumed run differs from the uninterrupted run"
    # 5. forgetting guard (round two): a guard that can never be met stops the phase at its first
    #    evaluation, after a reference evaluation before the first update, and keeps guard weights
    m = json.loads(Path(mcfg).read_text())
    m["training"]["phases"][0].update(
        eval_every=2,
        metric="heldout_bpb",
        forgetting_guard={"max_rise": -0.5, "exclude_prefixes": ["heldout.dev.b"]},
    )
    gcfg = tmp / "guard.json"
    gcfg.write_text(json.dumps(m))
    out3 = tmp / "guard"
    run(
        ["--model", gcfg]
        + base[2:]
        + [
            "--out",
            out3,
            "--start",
            "fresh",
            "--exec",
            "eager",
            "--batch",
            "8",
            "--skip-device-check",
        ]
    )
    r4 = json.loads((out3 / "gpu_report.json").read_text())
    assert r4["stopped_because"] == "forgetting guard" and not r4["finished"], r4
    assert (out3 / "weights" / "boop-2-pretrain-guard-end.pt").exists()
    ev = [json.loads(x) for x in (out3 / "eval_log.jsonl").read_text().splitlines()]
    assert ev[0].get("reference") and ev[0]["update"] == 0 and ev[1]["update"] == 2, ev
    assert r4["counters"]["guard_reference_pretrain"] == ev[0]["heldout.dev.a"]["bits_per_byte"], (
        r4["counters"]
    )
    print(
        "smoke ok:",
        json.dumps(
            {
                "device_check_s": dc["seconds"],
                "first_losses": dc["first_losses"],
                "resume": r3["resumed_from"]["progress"],
                "identical_after_resume": same,
            }
        ),
    )


if __name__ == "__main__":
    main()
