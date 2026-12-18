"""Boop-1.1: its files, its relationship to Boop-1, and its browser export.

Boop-1's own files are checked by test_model.py and test_export.py, which must keep passing unchanged:
Boop-1.1 is published alongside Boop-1 and never replaces it.
"""

import json
import subprocess
import sys

import pytest
import torch

from boop.export import export
from boop.inference import load_boop
from boop.paths import model_config, model_dir, registry
from boop.reference import generate, last_logits
from conftest import sha256

MODEL = "boop-1.1"


@pytest.fixture(scope="module")
def cfg():
    return model_config(MODEL)


@pytest.fixture(scope="module")
def mdir():
    return model_dir(MODEL)


@pytest.fixture(scope="module")
def boop11():
    return load_boop(model=MODEL)


def test_weights_match_config(mdir, cfg):
    w = mdir / cfg["weights"]["file"]
    assert w.stat().st_size == cfg["weights"]["bytes"]
    assert sha256(w) == cfg["weights"]["sha256"]
    assert (
        next(a for a in cfg["assets"] if a["file"] == cfg["weights"]["file"])["sha256"]
        == cfg["weights"]["sha256"]
    )


def test_same_architecture_and_parameters_as_boop_1(boop11, cfg, boop1_config):
    model, tok = boop11
    assert model.num_params() == cfg["parameters"] == boop1_config["parameters"] == 1036672
    assert cfg["architecture"] == boop1_config["architecture"]
    assert tok.vocab_size == 96


def test_continues_from_boop_1s_released_checkpoint(cfg, boop1_config):
    base = cfg["base_model"]
    assert base["id"] == "boop-1" and base["release_tag"] == boop1_config["release_tag"]
    released = next(a for a in boop1_config["assets"] if a["file"] == base["checkpoint"])
    assert base["sha256"] == released["sha256"]


def test_weights_differ_from_boop_1(boop11, boop1, cfg, boop1_config):
    assert cfg["weights"]["sha256"] != boop1_config["weights"]["sha256"]
    a, b = boop11[0].state_dict(), boop1[0].state_dict()
    assert a.keys() == b.keys()
    assert any(not torch.equal(a[k], b[k]) for k in a)


def test_release_tag_names_the_generation(cfg):
    assert cfg["release_tag"] == f"boop-1-v{cfg['version']}" == "boop-1-v1.1.0"


def test_exactly_one_default_model():
    defaults = [m["id"] for m in registry()["models"] if m.get("default")]
    assert len(defaults) == 1


def test_export_is_byte_identical_to_the_committed_files(tmp_path, mdir, cfg):
    committed = json.loads((mdir / "browser/boop-1.1.manifest.json").read_text())
    man, binf = export(
        mdir / "boop-1.1.pt", mdir / "tokenizer.json", tmp_path, MODEL, committed["model"]
    )
    assert (
        sha256(binf)
        == sha256(mdir / "browser/boop-1.1.weights.bin")
        == committed["weights"]["sha256"]
    )
    assert json.loads(man.read_text()) == committed
    assert committed["source"]["sha256"] == cfg["weights"]["sha256"]


@pytest.mark.parametrize("index", range(5))
def test_parity_fixtures_still_hold(boop11, root, index):
    """The browser's expected outputs for Boop-1.1 (web/tests/fixtures) come from these weights."""
    model, tok = boop11
    case = json.loads((root / "web/tests/fixtures/boop-1.1-parity.json").read_text())["cases"][
        index
    ]
    ids = tok.encode(case["prompt"])[-model.cfg.block_size :]
    assert max(abs(a - b) for a, b in zip(last_logits(model, ids), case["logits"])) < 1e-4
    assert (
        generate(
            model,
            tok,
            case["prompt"],
            case["max_new_chars"],
            temperature=0,
            top_k=0,
            stop_at_newline=case["stop_at_newline"],
        )
        == case["greedy"]
    )


def test_training_script_refuses_to_write_into_models(root):
    result = subprocess.run(
        [
            sys.executable,
            str(root / "training/boop-1.1/train.py"),
            "--init-from",
            "x",
            "--out-dir",
            str(root / "models/boop-1/should-not-exist"),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert not (root / "models/boop-1/should-not-exist").exists()


def test_training_script_will_not_start_from_random_weights(root, tmp_path):
    result = subprocess.run(
        [sys.executable, str(root / "training/boop-1.1/train.py"), "--out-dir", str(tmp_path)],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "--init-from" in result.stderr + result.stdout
