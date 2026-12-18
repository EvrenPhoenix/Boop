"""Boop-1.6: released weights, lineage from Boop-1.5, export, parity and training safeguards.

Earlier generations' files are checked by their own tests, which must keep passing unchanged.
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

MID = "boop-1.6"


@pytest.fixture(scope="module")
def boop16():
    return load_boop(MID)


def test_weights_match_config_and_checksums(boop16):
    d, cfg = model_dir(MID), model_config(MID)
    assert sha256(d / cfg["weights"]["file"]) == cfg["weights"]["sha256"]
    for line in (d / "SHA256SUMS.txt").read_text().splitlines():
        digest, name = line.split()
        assert sha256(d / name) == digest, name


def test_same_architecture_and_size_as_boop_1_5(boop16):
    m, tok = boop16
    m15, tok15 = load_boop("boop-1.5")
    assert m.cfg.to_dict() == m15.cfg.to_dict()
    assert m.num_params() == m15.num_params() == model_config(MID)["parameters"] == 5034369
    assert tok.chars == tok15.chars
    assert sha256(model_dir(MID) / "tokenizer.json") == sha256(
        model_dir("boop-1.5") / "tokenizer.json"
    )


def test_continues_from_released_boop_1_5(boop16):
    cfg = model_config(MID)
    base = cfg["base_model"]
    assert base["id"] == "boop-1.5"
    assert base["weights_sha256"] == model_config("boop-1.5")["weights"]["sha256"]
    m, _ = boop16
    m15, _ = load_boop("boop-1.5")
    assert any(
        not torch.equal(a, b) for a, b in zip(m.state_dict().values(), m15.state_dict().values())
    )


def test_registry(boop16):
    models = registry()["models"]
    ids = [m["id"] for m in models]
    assert {"boop-1", "boop-1.1", "boop-1.5", MID} <= set(ids)
    assert sum(1 for m in models if m.get("default")) == 1
    entry = next(m for m in models if m["id"] == MID)
    assert entry["release_tag"] == model_config(MID)["release_tag"] == "boop-1-v1.6.0"
    assert entry["parameters"] == 5034369


def test_export_is_reproducible(boop16, tmp_path):
    d, cfg = model_dir(MID), model_config(MID)
    manifest = json.loads((d / cfg["browser"]["manifest"]).read_text())
    assert manifest["formatVersion"] == 2
    man, binary = export(
        d / cfg["weights"]["file"], d / cfg["tokenizer"], tmp_path, MID, manifest["model"]
    )
    assert json.loads(man.read_text()) == manifest
    assert (
        sha256(binary)
        == manifest["weights"]["sha256"]
        == sha256(d / "browser" / f"{MID}.weights.bin")
    )
    assert binary.stat().st_size == 4 * cfg["parameters"]


def test_browser_reference(boop16, root):
    m, tok = boop16
    fixture = json.loads((root / f"web/tests/fixtures/{MID}-parity.json").read_text())
    assert fixture["weights_sha256"] == model_config(MID)["weights"]["sha256"]
    for c in fixture["cases"]:
        ids = tok.encode(c["prompt"])[-512:]
        logits = last_logits(m, ids)
        assert max(abs(a - b) for a, b in zip(logits, c["logits"])) < 1e-4
        assert (
            generate(
                m,
                tok,
                c["prompt"],
                c["max_new_chars"],
                temperature=0,
                stop_at_newline=c["stop_at_newline"],
            )
            == c["greedy"]
        )


def test_trainer_refuses_models_folder_and_needs_a_start(root):
    script = str(root / "training/boop-1.6/train.py")
    r = subprocess.run(
        [
            sys.executable,
            script,
            "--init-from",
            str(root / "models/boop-1.5/boop-1.5.pt"),
            "--out",
            str(root / "models/boop-1.5/should-not-exist"),
        ],
        capture_output=True,
    )
    assert r.returncode and b"Refusing to write" in r.stderr
    assert not (root / "models/boop-1.5/should-not-exist").exists()
    r = subprocess.run(
        [sys.executable, script, "--out", str(root / "runs/never")], capture_output=True
    )
    assert r.returncode and b"continues Boop-1.5" in r.stderr


def test_downloaded_checkpoint_restores(boop16):
    """The released resumable checkpoint (if downloaded) holds these weights and a full training state."""
    m, _ = boop16
    cfg = model_config(MID)
    asset = next(a for a in cfg["assets"] if "-checkpoint-" in a["file"])
    path = model_dir(MID) / "checkpoints" / asset["file"]
    if not path.exists():
        pytest.skip(f"run: python scripts/download_assets.py {MID}")
    assert sha256(path) == asset["sha256"]
    ck = torch.load(path, weights_only=False)
    assert ck["step"] == cfg["training"]["steps"]
    assert ck["config"] == m.cfg.to_dict()
    assert all(torch.equal(ck["model"][k], v) for k, v in m.state_dict().items())
    assert {"optimizer", "python_rng", "torch_rng", "data", "history", "init", "hyper"} <= ck.keys()
    assert ck["init"]["sha256"] == model_config("boop-1.5")["weights"]["sha256"]
