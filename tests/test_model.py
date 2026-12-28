"""The released Boop-1 weights load, are the ones that were trained, and match their documentation."""

import json

import torch

from boop.paths import registry
from conftest import sha256


def test_weights_are_byte_identical_to_the_release(boop1_dir, boop1_config):
    w = boop1_dir / boop1_config["weights"]["file"]
    assert w.stat().st_size == boop1_config["weights"]["bytes"]
    assert (
        sha256(w)
        == boop1_config["weights"]["sha256"]
        == "be205cec35aaa6b35dfc1c5772cc80b0052c39c3e8f0e0e3bd00f1ae55e89be3"
    )


def test_original_manifest_still_matches(boop1_dir):
    """ORIGINAL-SHA256SUMS.txt lists the files as trained; the weights file kept its bytes when it moved."""
    lines = (boop1_dir / "ORIGINAL-SHA256SUMS.txt").read_text().splitlines()
    original = dict(reversed(line.split(maxsplit=1)) for line in lines if line.strip())
    assert original["checkpoints/boop1.pt"] == sha256(boop1_dir / "boop-1.pt")


def test_parameter_count(boop1):
    model, _ = boop1
    assert model.num_params() == 1_036_672


def test_architecture_matches_config(boop1, boop1_config):
    model, tok = boop1
    arch = boop1_config["architecture"]
    cfg = model.cfg
    assert (cfg.vocab_size, cfg.block_size, cfg.n_layer, cfg.n_head, cfg.n_embd) == (
        arch["vocab_size"],
        arch["block_size"],
        arch["n_layer"],
        arch["n_head"],
        arch["n_embd"],
    )
    assert tok.vocab_size == cfg.vocab_size
    assert model.lm_head.weight is model.tok_emb.weight, (
        "output layer should be tied to the embedding"
    )


def test_registry_and_config_agree(root):
    for entry in registry()["models"]:
        cfg = json.loads((root / "models" / entry["id"] / "config.json").read_text())
        assert cfg["id"] == entry["id"]
        assert cfg["release_tag"] == entry["release_tag"]
        assert (root / entry["browser_manifest"]).is_file()


def test_assets_in_repository_match_checksums(boop1_dir, boop1_config):
    for asset in boop1_config["assets"]:
        if asset.get("in_repository"):
            assert sha256(boop1_dir / asset["file"]) == asset["sha256"], asset["file"]


def test_forward_pass_is_finite(boop1):
    model, tok = boop1
    x = torch.tensor([tok.encode("User: hi\nBoop:")])
    logits, _ = model(x)
    assert logits.shape == (1, x.shape[1], 96)
    assert torch.isfinite(logits).all()


def test_downloaded_assets_match_checksums(boop1_dir, boop1_config):
    """Large assets fetched by scripts/download_assets.py (if present) are intact."""
    for asset in boop1_config["assets"]:
        p = boop1_dir / "checkpoints" / asset["file"]
        if not asset.get("in_repository") and p.is_file():
            assert sha256(p) == asset["sha256"], asset["file"]
