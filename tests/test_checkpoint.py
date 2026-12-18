"""The step-7,499 training checkpoint loads, matches the released weights and can resume training.

The checkpoint (12.5 MB) is not stored in the main branch; fetch it with
`python scripts/download_assets.py`. These tests are skipped when it is absent.
"""

import importlib.util
import shutil
import subprocess
import sys
from types import SimpleNamespace

import torch

from boop.model import Boop, BoopConfig
from conftest import downloaded_asset, sha256

CHECKPOINT = "boop-1-checkpoint-step7499.pt"


def load_checkpoint(boop1_config):
    path = downloaded_asset(CHECKPOINT)
    expected = next(a for a in boop1_config["assets"] if a["file"] == CHECKPOINT)
    assert sha256(path) == expected["sha256"]
    return path, torch.load(path, map_location="cpu", weights_only=False)


def test_checkpoint_holds_the_full_training_state(boop1_config):
    _, ck = load_checkpoint(boop1_config)
    assert {
        "model",
        "optimiser",
        "iter",
        "config",
        "args",
        "best_val",
        "torch_rng",
        "batch_rng",
    } <= ck.keys()
    assert ck["iter"] == 7499
    assert ck["args"]["max_iters"] == 7500


def test_checkpoint_weights_equal_the_released_weights(boop1, boop1_config):
    _, ck = load_checkpoint(boop1_config)
    released = boop1[0].state_dict()
    assert ck["model"].keys() == released.keys()
    assert all(torch.equal(ck["model"][k], released[k]) for k in released)


def test_optimiser_state_restores(root, boop1_config):
    _, ck = load_checkpoint(boop1_config)
    spec = importlib.util.spec_from_file_location("boop1_train", root / "training/boop-1/train.py")
    train = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(train)
    model = Boop(BoopConfig(**ck["config"]))
    model.load_state_dict(ck["model"])
    opt = train.model_optimiser(model, SimpleNamespace(lr=2e-3, weight_decay=0.05))
    opt.load_state_dict(ck["optimiser"])
    assert len(opt.state) == len(list(model.parameters()))
    assert all(int(s["step"]) == 7500 for s in opt.state.values())


def test_training_resumes_from_the_checkpoint(tmp_path, root, boop1_config):
    path, _ = load_checkpoint(boop1_config)
    data = tmp_path / "data"
    data.mkdir()
    shutil.copy(root / "datasets/boop-1/v2/build_dataset.py", data)
    subprocess.run(
        [sys.executable, "-I", str(data / "build_dataset.py")], check=True, capture_output=True
    )
    out = tmp_path / "run"
    result = subprocess.run(
        [
            sys.executable,
            str(root / "training/boop-1/train.py"),
            "--resume",
            str(path),
            "--max-iters",
            "7502",
            "--data-dir",
            str(data),
            "--out-dir",
            str(out),
            "--batch-size",
            "4",
            "--eval-batches",
            "1",
            "--threads",
            "1",
        ],
        capture_output=True,
        text=True,
        cwd=root,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "resumed from step 7499" in result.stdout
    ck = torch.load(out / "ckpt_latest.pt", map_location="cpu", weights_only=False)
    assert ck["iter"] == 7501
    assert (out / "final.pt").is_file()
    assert (
        sha256(path) == next(a for a in boop1_config["assets"] if a["file"] == CHECKPOINT)["sha256"]
    )


def test_training_refuses_to_write_into_models(tmp_path, root):
    result = subprocess.run(
        [
            sys.executable,
            str(root / "training/boop-1/train.py"),
            "--out-dir",
            str(root / "models/boop-1/should-not-exist"),
            "--max-iters",
            "1",
        ],
        capture_output=True,
        text=True,
        cwd=root,
    )
    assert result.returncode != 0
    assert not (root / "models/boop-1/should-not-exist").exists()
