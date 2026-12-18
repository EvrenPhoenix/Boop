"""Released v2 export, causal masking, token boundaries and checkpoint state."""

import json
import subprocess
import sys
import pytest
import torch

from boop.export import export
from boop.inference import load_boop
from boop.paths import model_config, model_dir
from boop.reference import generate, last_logits
from boop.tokeniser import CharTokeniser
from conftest import sha256

MID = "boop-1.5"


@pytest.fixture(scope="module")
def boop15():
    return load_boop(MID)


def test_word_tokenizer(boop15, tmp_path):
    _, tok = boop15
    text = "User: what's your name?\nBoop: My name is Boop! 0023 PaZrx"
    assert tok.vocab_size == len(tok.stoi) == 1024
    assert tok.decode(tok.encode(text)) == text
    assert len(tok.encode(text)) < len(text)
    assert len(tok.encode("0023")) == 4
    assert tok.decode(tok.encode("“O’Hara” — 🐾")) == '"O\'Hara" - ?'
    tok.save(tmp_path / "tok.json")
    assert CharTokeniser.load(tmp_path / "tok.json").encode(text) == tok.encode(text)


def test_causal_pointer_and_size(boop15):
    m, _ = boop15
    assert m.num_params() == model_config(MID)["parameters"] == 5034369
    assert m.tok_emb.weight is m.lm_head.weight
    assert m.cfg.block_size == 512
    x = torch.randint(0, 1024, (1, 512))
    with torch.no_grad():
        logits, _ = m(x)
        short, _ = m(x[:, :35])
    torch.testing.assert_close(logits[:, :35], short, atol=1e-4, rtol=0)
    assert torch.isfinite(logits).all()


def test_export_and_checksums(boop15, tmp_path):
    d, cfg = model_dir(MID), model_config(MID)
    for line in (d / "SHA256SUMS.txt").read_text().splitlines():
        digest, name = line.split()
        assert sha256(d / name) == digest
    weights = d / cfg["weights"]["file"]
    assert sha256(weights) == cfg["weights"]["sha256"]
    manifest = json.loads((d / cfg["browser"]["manifest"]).read_text())
    assert manifest["formatVersion"] == 2
    man, binary = export(weights, d / cfg["tokenizer"], tmp_path, MID, manifest["model"])
    assert json.loads(man.read_text()) == manifest
    assert sha256(binary) == manifest["weights"]["sha256"]
    assert binary.stat().st_size == 4 * cfg["parameters"]


def test_browser_reference(boop15, root):
    m, tok = boop15
    fixture = json.loads((root / f"web/tests/fixtures/{MID}-parity.json").read_text())
    for c in fixture["cases"]:
        ids = tok.encode(c["prompt"])[-512:]
        logits = last_logits(m, ids)
        assert len(logits) == len(c["logits"]) == 1024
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


def test_guard_training(root):
    result = subprocess.run(
        [
            sys.executable,
            str(root / f"training/{MID}/train.py"),
            "--out",
            str(root / "models/boop-1/should-not-exist"),
        ],
        capture_output=True,
    )
    assert result.returncode and b"Refusing to write" in result.stderr


def test_downloaded_checkpoint(boop15):
    m, _ = boop15
    cfg = model_config(MID)
    asset = next(a for a in cfg["assets"] if "-checkpoint-" in a["file"])
    path = model_dir(MID) / "checkpoints" / asset["file"]
    if not path.exists():
        pytest.skip("Download the Boop-1.5 checkpoint to verify training state")
    assert sha256(path) == asset["sha256"]
    ck = torch.load(path, weights_only=True)
    assert ck["step"] == cfg["training"]["steps"]
    assert ck["config"] == m.cfg.to_dict()
    assert len(ck["optimizer"]["state"]) == len(list(m.parameters()))
    assert all(int(s["step"]) == ck["step"] for s in ck["optimizer"]["state"].values())
    assert all(torch.equal(ck["model"][name], v) for name, v in m.state_dict().items())
    assert {"torch_rng", "python_rng", "data", "history", "steps"} <= ck.keys()
