"""Host checks for the shared Boop training system (no accelerator, no training of Boop).

Configs, GPU <-> TPU checkpoint portability, portable weights, pre-flight refusals and the two trainer
notebooks' safety defaults. Uses a tiny stand-in model; the TPU engine is built without torch_xla,
which its constructor does not need.
"""

import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from training.common import checkpoint as ckpt  # noqa: E402
from training.common import config as C  # noqa: E402
from training.common import safety, weights as W  # noqa: E402


class FakeX:
    device = torch.device("cpu")
    rank, world = 0, 1

    def print0(self, *a):
        pass

    def memory(self):
        return {"used_bytes": 1, "total_bytes": 2**34}


def tiny_plan(hw="t4x2"):
    plan = C.load("boop-2", hw)
    plan = json.loads(json.dumps(plan))
    plan["model"].update(vocab=300, width=32, layers=1, heads=2, head_dim=16, ffn=64)
    m = plan["model"]
    m["parameters"] = 300 * 32 + (4 * 32 * 32 + 3 * 32 * 64 + 2 * 32) + 32
    return plan


# ------------------------------------------------------------------------------------- configs
def test_real_configs_load_and_share_the_recipe():
    g, t = C.load("boop-2", "t4x2"), C.load("boop-2", "v5e-8")
    assert g["recipe_sha256"] == t["recipe_sha256"]  # hardware never enters the fingerprint
    assert g["model"]["parameters"] == 100_682_496 and g["global_positions_per_update"] == 131_072
    assert g["hardware"]["devices"] == 2 and t["hardware"]["devices"] == 8
    assert g["session"]["cap_hours"] == 12.0 and t["session"]["cap_hours"] == 9.0


@pytest.mark.parametrize(
    "mutate, msg",
    [
        (lambda p: p["model"].update(parameters=1), "architecture has"),
        (lambda p: p["hardware"].update(devices=3), "must divide"),
        (lambda p: p["phases"][0].update(peak_lr=5.0), "implausible"),
        (lambda p: p.update(global_positions_per_update=7), "global_positions_per_update"),
    ],
)
def test_config_validation_names_the_problem(mutate, msg):
    p = json.loads(json.dumps(C.load("boop-2", "t4x2")))
    mutate(p)
    with pytest.raises(C.ConfigError, match=msg):
        C.validate(p)


# -------------------------------------------------------------------------------- portability
def make_engines():
    from training.gpu.backend import GpuEngine
    from training.tpu.backend import XlaEngine

    return GpuEngine(FakeX(), tiny_plan("t4x2")), XlaEngine(FakeX(), tiny_plan("v5e-8"))


def step(eng):
    for p in eng.model.parameters():
        p.grad = torch.randn_like(p) * 1e-2
    eng.opt.step(torch.tensor(eng.opt.hyper(1e-3)))


def test_gpu_checkpoint_resumes_on_tpu_engine_and_back(tmp_path):
    gpu, tpu = make_engines()
    for _ in range(3):
        step(gpu)
    gpu.scale = 1024.0
    fp = {"recipe_sha256": "r", "tokenizer_sha256": "t", "data_sha256": "d", "model": "boop-2"}
    ckpt.save(
        gpu.state({"phase_index": 0, "update": 3, "counters": {"nonpad_tokens": 5}}, fp, {}),
        tmp_path,
        0,
        3,
        fp,
    )
    st, meta = ckpt.load_best_available([tmp_path], fp, log=lambda *a: None)
    assert st["backend"] == "GpuEngine" and st["loss_scale"]["scale"] == 1024.0
    tpu.load(st)
    assert torch.equal(gpu.checksum(), tpu.checksum()) and tpu.opt.steps == 3
    assert all(torch.equal(a, b) for a, b in zip(gpu.opt.m, tpu.opt.m))
    # and back: a TPU checkpoint has no loss scale, so the GPU engine keeps its configured start
    gpu2, _ = make_engines()
    gpu2.load(tpu.state({"phase_index": 0, "update": 3, "counters": {}}, fp, {}))
    assert (
        torch.equal(gpu2.checksum(), tpu.checksum())
        and gpu2.scale == tiny_plan()["hardware"]["loss_scale"]["initial"]
    )


def test_portable_weights_round_trip_and_protection(tmp_path):
    gpu, tpu = make_engines()
    step(gpu)
    fp = {"recipe_sha256": "r", "tokenizer_sha256": "t", "data_sha256": "d", "model": "boop-2"}
    st = gpu.state({"phase_index": 1, "update": 9, "counters": {"nonpad_tokens": 7}}, fp, {})
    st["plan"] = tiny_plan()
    torch.save(st, tmp_path / "c.pt")
    side = W.export_checkpoint(tmp_path / "c.pt", tmp_path / "w.pt")
    assert side["source"]["backend"] == "GpuEngine" and side["counters"]["nonpad_tokens"] == 7
    sd, meta = W.load(tmp_path / "w.pt", expect_tokenizer="t")
    tpu.load_weights(sd)
    assert (
        torch.equal(tpu.checksum(), gpu.checksum()) and tpu.opt.steps == 0
    )  # weights only: fresh optimiser
    with pytest.raises(FileExistsError):
        W.export_checkpoint(tmp_path / "c.pt", tmp_path / "w.pt")
    with pytest.raises(ValueError, match="different tokeniser"):
        W.load(tmp_path / "w.pt", expect_tokenizer="other")
    b = bytearray((tmp_path / "w.pt").read_bytes())
    b[len(b) // 2] ^= 0xFF
    (tmp_path / "w.pt").write_bytes(bytes(b))
    with pytest.raises(ValueError, match="SHA-256"):
        W.load(tmp_path / "w.pt")


# ----------------------------------------------------------------------------------- pre-flight
def test_start_mode_refusals(tmp_path):
    fp = {"recipe_sha256": "r", "tokenizer_sha256": "t", "data_sha256": "d", "model": "boop-2"}
    ok, _ = safety.check_start("resume", fp, [tmp_path])
    assert not ok
    ok, _ = safety.check_start("fresh", fp, [tmp_path])
    assert ok
    st = {
        "model": {"w": torch.zeros(2)},
        "optimizer": {"m": 1},
        "progress": {"phase_index": 0, "update": 4, "phase": "pretrain"},
    }
    ckpt.save(st, tmp_path, 0, 4, fp)
    ok, why = safety.check_start("fresh", fp, [tmp_path])
    assert not ok and "fresh start refused" in why
    assert safety.check_start("fresh", fp, [tmp_path], allow_fresh_over_checkpoints=True)[0]
    assert safety.check_start("resume", fp, [tmp_path], n_phases=2)[0]
    st["progress"].update(update=9, finished=True)
    ckpt.save(st, tmp_path, 1, 9, fp)
    ok, why = safety.check_start("resume", fp, [tmp_path], n_phases=2)
    assert not ok and "already finished" in why
    ok, _ = safety.check_start("fresh", dict(fp, recipe_sha256="other"), [tmp_path])
    assert ok  # a different recipe's checkpoints are not this run's


def test_data_and_tokeniser_checks(tmp_path):
    plan = C.load("boop-2", "t4x2")
    man = {
        "tokenizer": {
            "sha256": plan["tokenizer"]["sha256"],
            "vocab_size": 20480,
            "specials": safety.SPECIALS,
        },
        "round_trip_ok": True,
        "packed": {"sft.dev": {}},
    }
    (tmp_path / "manifest.json").write_text(json.dumps(man))
    np.save(tmp_path / "pretrain.train.tokens.npy", np.zeros((2, 3), np.uint16))
    sums = "".join(f"{ckpt.sha256_file(p)}  {p.name}\n" for p in sorted(tmp_path.iterdir()))
    (tmp_path / "SHA256SUMS.txt").write_text(sums)
    ok, why = safety.check_data(plan, tmp_path)
    assert not ok and "different data build" in why  # not the configured build
    p2 = json.loads(json.dumps(plan))
    p2["data"]["sha256sums_sha256"] = ckpt.sha256_file(tmp_path / "SHA256SUMS.txt")
    ok, detail = safety.check_data(p2, tmp_path)
    assert ok and detail["files_hashed"] == 1
    np.save(tmp_path / "pretrain.train.tokens.npy", np.ones((2, 3), np.uint16))
    ok, why = safety.check_data(p2, tmp_path)
    assert not ok and "checksum mismatch" in why
    assert safety.check_tokeniser(plan, tmp_path)[0]
    man["tokenizer"]["vocab_size"] = 4096
    (tmp_path / "manifest.json").write_text(json.dumps(man))
    assert not safety.check_tokeniser(plan, tmp_path)[0]


def test_output_lock(tmp_path):
    a, b = safety.OutputLock(tmp_path), safety.OutputLock(tmp_path)
    assert a.acquire()[0]
    ok, why = b.acquire()
    assert not ok and "in use" in why
    a.release()
    assert b.acquire()[0]


# ------------------------------------------------------------------------------------ notebooks
def test_notebooks_are_inert_and_current(monkeypatch):
    from training.kaggle import notebooks as N

    for kind, k in N.KINDS.items():
        path = ROOT / "notebooks" / f"{k['slug']}.ipynb"
        stored = json.loads(path.read_text())
        assert stored == json.loads(json.dumps(N.notebook(kind))), (
            f"{path.name} is stale: run notebooks.py write"
        )
        assert all(not c.get("outputs") for c in stored["cells"] if c["cell_type"] == "code")
        s = N.settings_of(stored)
        assert s["ACTION"] == "none" and s["START"] in ("fresh", "resume")
        src = "".join("".join(c["source"]) for c in stored["cells"])
        assert "BUNDLE = None" in src and "kaggle.json" not in src and "KAGGLE_KEY" not in src
        # running every code cell as stored starts nothing
        calls = []
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: calls.append(a))
        monkeypatch.chdir(ROOT)
        g = {}
        out = io.StringIO()
        with redirect_stdout(out):
            for c in stored["cells"]:
                if c["cell_type"] == "code":
                    exec(compile("".join(c["source"]), path.name, "exec"), g)
        assert not calls and "nothing was started" in out.getvalue()


def test_notebook_finds_inputs_wherever_they_are_mounted(tmp_path):
    import glob
    import os
    import time

    from training.kaggle import notebooks as N

    run = "".join(N.notebook("tpu")["cells"][3]["source"])
    ns = {"glob": glob, "os": os, "time": time, "DATA": None}
    exec(run.split("def data_dir():")[0], ns)
    root = tmp_path / "input"
    ns["INPUT_ROOT"] = str(root)
    (root / "some-data" / "data").mkdir(parents=True)
    (root / "some-data" / "data" / "manifest.json").write_text("{}")
    asked = f"{root}/notebooks/someone/some-data/data/manifest.json"  # the CPU layout; mounted without it here
    assert ns["mounted"](asked, wait=0) == f"{root}/some-data/data/manifest.json"
    assert ns["mounted"]("/elsewhere/file", wait=0) == "/elsewhere/file"
    assert ns["mounted"](None) is None
    with pytest.raises(SystemExit, match="input not found"):
        ns["mounted"](f"{root}/notebooks/someone/absent/data/manifest.json", wait=0)


def test_notebook_push_guards(tmp_path, monkeypatch):
    from training.kaggle import notebooks as N

    monkeypatch.setattr(
        N,
        "build_kaggle",
        lambda kind, out, settings, accelerator, resume_from: (
            tmp_path,
            "sha",
            dict(N.settings_of(N.notebook(kind, settings))),
        ),
    )
    with pytest.raises(SystemExit, match="owner-authorised"):
        N.main(["push", "gpu", "--out", str(tmp_path), "--set", "ACTION=train", "--run"])
    with pytest.raises(SystemExit, match="ACTION 'none'"):
        N.main(["push", "gpu", "--out", str(tmp_path), "--set", "ACTION=train"])
    with pytest.raises(SystemExit, match="must be one of"):
        N.apply_settings('ACTION = "none"\n', {"ACTION": "go"})
    monkeypatch.setattr(N, "boop_sessions_active", lambda: ["evrenphoenix/boop-gpu-trainer"])
    with pytest.raises(SystemExit, match="already queued or running"):
        N.main(
            [
                "push",
                "tpu",
                "--out",
                str(tmp_path),
                "--set",
                "ACTION=train",
                "--run",
                "--owner-authorised",
            ]
        )
    # superseding is only for this notebook's own queued version: never a running one or another kernel
    args = [
        "push",
        "tpu",
        "--out",
        str(tmp_path),
        "--set",
        "ACTION=train",
        "--run",
        "--owner-authorised",
        "--supersede-queued",
    ]
    monkeypatch.setattr(N, "session_status", lambda ref: "QUEUED")
    with pytest.raises(SystemExit, match="already queued or running"):
        N.main(args)  # the busy kernel is the GPU trainer
    monkeypatch.setattr(N, "boop_sessions_active", lambda: ["evrenphoenix/boop-tpu-trainer"])
    monkeypatch.setattr(N, "session_status", lambda ref: "RUNNING")
    with pytest.raises(SystemExit, match="already queued or running"):
        N.main(args)


def test_kaggle_copy_embeds_a_verified_bundle(tmp_path):
    from training.kaggle import notebooks as N

    folder, sha, s = N.build_kaggle("tpu", tmp_path, {}, accelerator=False, resume_from=[])
    meta = json.loads((folder / "kernel-metadata.json").read_text())
    assert (
        meta["is_private"]
        and not meta["enable_tpu"]
        and not meta["enable_gpu"]
        and not meta["enable_internet"]
    )
    nb = json.loads((folder / "boop-tpu-trainer.ipynb").read_text())
    g = {}
    exec(compile("".join(nb["cells"][2]["source"]), "load", "exec"), g)
    assert (
        g["BUNDLE_SHA256"] == sha
        and (g["CODE"] / "training/common/loop.py").exists()
        and s["ACTION"] == "none"
    )


def test_weight_soup_averages_and_records_sources(tmp_path):
    """training.common.weights.soup: a verified uniform average with provenance; mismatched models are refused."""
    import torch
    from training.common import weights as W

    kw = dict(recipe_sha256="r", tokenizer_sha256="t", model_cfg={"width": 2})
    a = {"w": torch.tensor([1.0, 2.0]), "b": torch.tensor([0.5])}
    b = {"w": torch.tensor([3.0, 6.0]), "b": torch.tensor([1.5])}
    W.save(a, tmp_path / "a.pt", name="a", **kw)
    W.save(b, tmp_path / "b.pt", name="b", **kw)
    side = W.soup([tmp_path / "a.pt", tmp_path / "b.pt"], tmp_path / "s.pt", name="s")
    sd, meta = W.load(tmp_path / "s.pt")
    assert torch.equal(sd["w"], torch.tensor([2.0, 4.0])) and torch.equal(
        sd["b"], torch.tensor([1.0])
    )
    assert [x["sha256"] for x in side["source"]["soup_of"]] == [
        json.loads((tmp_path / f"{n}.json").read_text())["sha256"] for n in ("a", "b")
    ]
    W.save(
        a,
        tmp_path / "c.pt",
        name="c",
        recipe_sha256="r",
        tokenizer_sha256="other",
        model_cfg={"width": 2},
    )
    with pytest.raises(ValueError):
        W.soup([tmp_path / "a.pt", tmp_path / "c.pt"], tmp_path / "s2.pt", name="s2")


def _fake_data(d, rows_main, rows_replay):
    """A tiny data folder with the arrays the loop reads; random tokens, one segment per row."""
    rng = np.random.default_rng(0)
    packed = {}
    for name, rows in (
        ("cpt.train", rows_main),
        ("replay.train", rows_replay),
        ("heldout.dev.a", 2),
        ("sft.dev", 2),
    ):
        np.save(d / f"{name}.tokens.npy", rng.integers(6, 300, (rows, 1025)).astype(np.uint16))
        np.save(d / f"{name}.seg.npy", np.ones((rows, 1025), np.int16))
        packed[name] = {"rows": rows}
    (d / "manifest.json").write_text(
        json.dumps({"packed": packed, "token_bytes": [3] * 300, "tokenizer": {"sha256": "t"}})
    )
    (d / "SHA256SUMS.txt").write_text("")


def test_replay_reshuffles_when_the_run_draws_more_rows_than_exist():
    from training.common import data as D

    class A:
        def __init__(self, rows):
            self.rows = rows

    phase = {
        "name": "cpt",
        "data": "cpt.train",
        "replay": {"data": "replay.train", "rows_per_update": 32, "seed_offset": 13},
    }
    # the k2 run's real sizes: 21,167 updates of 32 replay rows from 48,000
    o = D.PhaseOrder(phase, {"cpt.train": A(2_032_101), "replay.train": A(48_000)}, 20261217, 128)
    assert o.updates == 21_167 and len(o.replay) == 21_167 * 32
    used = np.bincount(o.replay, minlength=48_000)
    assert used.max() - used.min() <= 1
    assert len({r for r in o.rows(0)}) == 128
    # a run that fits keeps the order earlier runs had
    small = D.PhaseOrder(phase, {"cpt.train": A(960), "replay.train": A(48_000)}, 20261217, 128)
    want = np.random.default_rng(20261217 + 13).choice(48_000, size=320, replace=False)
    assert np.array_equal(small.replay, want)


def test_shared_loop_runs_continued_pretraining_end_to_end(tmp_path):
    """Initial weights, replay, eval, forgetting guard, snapshots, checkpoint, resume and weights export."""
    import argparse

    from training.common import loop
    from training.common.engine import Engine

    class OneX(FakeX):
        def make_engine(self, plan):
            class E(Engine):
                def reduce_gradients(self):
                    pass

            return E(self, plan)

        def all_reduce_sum(self, t):
            return t

        def all_reduce_max(self, t):
            return t

        def barrier(self, tag):
            pass

        def sync(self):
            pass

        def wait(self):
            pass

    plan = tiny_plan("v5e-8")
    plan.update(
        name="tiny",
        global_rows_per_update=4,
        global_positions_per_update=4 * 1024,
        data={"train_arrays": ["cpt.train", "replay.train"]},
        phases=[
            {
                "name": "cpt",
                "data": "cpt.train",
                "epochs": 1,
                "peak_lr": 1e-4,
                "warmup_updates": 1,
                "final_lr_fraction": 0.1,
                "replay": {"data": "replay.train", "rows_per_update": 1, "seed_offset": 13},
                "metric": "heldout_bpb",
                "forgetting_guard": {"max_rise": 10.0},
                "snapshots": 3,
                "eval_every": 1,
            }
        ],
    )
    plan["eval"] = {"every_updates": 1, "heldout_rows_per_source": 2, "sft_dev_rows": 2}
    data = tmp_path / "data"
    data.mkdir()
    _fake_data(data, rows_main=9, rows_replay=2)  # 3 updates draw 3 replay rows from 2
    x = OneX()
    (tmp_path / "out").mkdir()  # cli.run_session makes this before the loop in a real session
    init = tmp_path / "init.pt"
    W.save(
        x.make_engine(plan).model.state_dict(),
        init,
        name="tiny",
        recipe_sha256=plan["recipe_sha256"],
        tokenizer_sha256="t",
        model_cfg=plan["model"],
    )
    base = dict(
        data=str(data),
        out=str(tmp_path / "out"),
        batch=4,
        accum=1,
        max_hours=None,
        max_updates=2,
        stop_after_phase=None,
        resume_search=[],
        log_every=1,
        eval_every=1,
    )
    first = loop.train(
        x, argparse.Namespace(start="fresh", init_weights=str(init), **base), plan, {}
    )
    assert first["stopped_because"] == "update budget" and not first["finished"]
    base["max_updates"] = None
    second = loop.train(x, argparse.Namespace(start="resume", init_weights=None, **base), plan, {})
    assert second["finished"] and second["resumed_from"]["progress"]["update"] == 2
    out = tmp_path / "out"
    W.load(out / "weights" / "tiny-cpt-end.pt")
    assert (out / "snapshots" / "best-cpt.pt").exists() and list((out / "checkpoints").glob("*.pt"))


def test_tpu_entry_point_drops_the_multi_host_variables(monkeypatch):
    """Left in place, Kaggle's presets made all eight processes fail with 'Expected 8 worker addresses, got 1'."""
    import os

    from training.tpu import train as T

    monkeypatch.setenv("TPU_PROCESS_ADDRESSES", "local")
    monkeypatch.setenv("CLOUD_TPU_TASK_ID", "0")
    monkeypatch.setenv("TPU_WORKER_ID", "0")
    T.single_host_env()
    assert "TPU_PROCESS_ADDRESSES" not in os.environ and "CLOUD_TPU_TASK_ID" not in os.environ
    assert os.environ["TPU_WORKER_ID"] == "0"
