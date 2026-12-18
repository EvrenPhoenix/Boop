"""Boop-1.7: released weights, configuration, the int8 browser download, parity and the training state.

Earlier generations' files are checked by their own tests, which must keep passing unchanged.
"""

import json

import pytest
import torch

from boop.export import dequantise_rows, export, quantise_rows
from boop.inference import load_boop
from boop.paths import model_config, model_dir, registry
from boop.reference import generate, last_logits
from conftest import sha256

MID = "boop-1.7"


@pytest.fixture(scope="module")
def boop17():
    return load_boop(MID)


@pytest.fixture(scope="module")
def boop17_int8():
    """The PyTorch model with the browser download's rounding applied, as the browser runs it."""
    m, tok = load_boop(MID)
    with torch.no_grad():
        for k, t in m.state_dict().items():
            if t.dim() == 2 and k != "lm_head.weight":
                t.copy_(dequantise_rows(*quantise_rows(t)))
    return m, tok


def test_files_match_config_and_checksums(boop17):
    d, cfg = model_dir(MID), model_config(MID)
    assert sha256(d / cfg["weights"]["file"]) == cfg["weights"]["sha256"]
    assert (d / cfg["weights"]["file"]).stat().st_size == cfg["weights"]["bytes"]
    for line in (d / "SHA256SUMS.txt").read_text().splitlines():
        digest, name = line.split()
        assert sha256(d / name) == digest, name
    repo_assets = [a for a in cfg["assets"] if a["in_repository"]]
    assert [a["file"] for a in repo_assets] == [cfg["weights"]["file"]]
    assert repo_assets[0]["sha256"] == cfg["weights"]["sha256"]


def test_architecture_size_and_context(boop17):
    m, tok = boop17
    cfg = model_config(MID)
    assert m.num_params() == cfg["parameters"] == 10_942_209
    a = cfg["architecture"]
    assert (
        (m.cfg.vocab_size, m.cfg.n_layer, m.cfg.n_head, m.cfg.n_embd, m.cfg.ff_hidden)
        == (a["vocab_size"], a["n_layer"], a["n_head"], a["n_embd"], a["feed_forward"])
        == (3072, 8, 5, 320, 864)
    )
    # The released context is the trained sequence length: positions beyond 512 were never trained.
    assert m.cfg.block_size == a["block_size"] == a["trained_sequence_length"] == 512
    assert len(tok.vocab) == 3072
    assert cfg["base_model"] is None and cfg["training"]["initialised_from"] is None


def test_registry_makes_boop_1_7_the_default():
    models = registry()["models"]
    assert [m["id"] for m in models if m.get("default")] == [MID]
    entry = next(m for m in models if m["id"] == MID)
    assert entry["release_tag"] == model_config(MID)["release_tag"] == "boop-1-v1.7.0"
    assert entry["parameters"] == 10_942_209
    assert entry["browser_manifest"] == f"models/{MID}/{model_config(MID)['browser']['manifest']}"
    for old in ("boop-1", "boop-1.1", "boop-1.5", "boop-1.6"):
        assert any(m["id"] == old and m["status"] == "available" for m in models)


def test_int8_download_was_adopted_by_the_fixed_rule(root):
    verdict = json.loads((root / "evaluations/boop-1.7/results/quantisation.json").read_text())
    assert verdict["offer_int8"]
    assert verdict["sampled_fp32"] - verdict["sampled_int8"] <= 0.015
    assert verdict["bpb_int8"] <= verdict["bpb_fp32"] * 1.01
    assert verdict["identical_greedy_replies"] >= 0.9
    manifest = json.loads((model_dir(MID) / model_config(MID)["browser"]["manifest"]).read_text())
    assert (
        manifest["weights"]["dtype"]
        == model_config(MID)["browser"]["weights_dtype"]
        == "int8+float32"
    )


def test_browser_export_is_reproducible(tmp_path):
    d, cfg = model_dir(MID), model_config(MID)
    manifest = json.loads((d / cfg["browser"]["manifest"]).read_text())
    assert manifest["formatVersion"] == 3
    assert manifest["source"]["sha256"] == cfg["weights"]["sha256"]
    man, binary = export(
        d / cfg["weights"]["file"],
        d / cfg["tokenizer"],
        tmp_path,
        MID,
        manifest["model"],
        int8=True,
    )
    assert json.loads(man.read_text()) == manifest
    assert (
        sha256(binary)
        == manifest["weights"]["sha256"]
        == sha256(d / "browser" / f"{MID}.weights.bin")
    )
    assert binary.stat().st_size == cfg["browser"]["weights_bytes"]


def test_browser_reference(boop17_int8, root):
    m, tok = boop17_int8
    fixture = json.loads((root / f"web/tests/fixtures/{MID}-parity.json").read_text())
    assert fixture["weights_sha256"] == model_config(MID)["weights"]["sha256"]
    assert fixture["browser_weights"] == "int8+float32"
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


def test_knows_its_creator(boop17):
    m, tok = boop17
    from boop.inference import chat_prompt

    reply = generate(m, tok, chat_prompt([], "who made you?"), 80, temperature=0)
    assert "Evren" in reply


def test_downloaded_training_state_restores(boop17):
    """The released training state (if downloaded) is complete and continues the run that made these weights."""
    cfg = model_config(MID)
    d = model_dir(MID) / "checkpoints"
    files = {
        k: next(a for a in cfg["assets"] if f"-{k}-" in a["file"])
        for k in ("checkpoint", "optimiser")
    }
    if not all((d / a["file"]).exists() for a in files.values()):
        pytest.skip(f"run: python scripts/download_assets.py {MID} --all")
    for a in files.values():
        assert sha256(d / a["file"]) == a["sha256"]
    ck = torch.load(d / files["checkpoint"]["file"], weights_only=False)
    opt = torch.load(d / files["optimiser"]["file"], weights_only=False)
    assert ck["state"]["step"] == opt["step"] == cfg["training"]["final_coordinator_step"]
    assert {"model", "rng", "state", "base", "config", "plan", "data_meta"} <= ck.keys()
    assert {"state", "param_groups"} <= opt["opt"].keys()
    assert ck["tokeniser_sha256"] == sha256(model_dir(MID) / "tokenizer.json")
    assert any(
        g["version"] == cfg["training"]["global_version"]
        for g in ck["state"]["merges"]
        if "version" in g
    )
