"""The released Boop 2 files agree with each other. No inference: its weights are not in git."""

import hashlib
import json

import pytest

from boop.paths import model_config, model_dir, registry

DEFAULT = "boop-2.1"
BOTH = ["boop-2", "boop-2.1"]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_boop_2_1_is_the_default():
    assert [m["id"] for m in registry()["models"] if m.get("default")] == [DEFAULT]


@pytest.mark.parametrize("MID", BOTH)
def test_registry_entry_matches_config(MID):
    models = registry()["models"]
    entry = next(m for m in models if m["id"] == MID)
    cfg = model_config(MID)
    assert entry["release_tag"] == cfg["release_tag"] == f"boop-2-v{cfg['version']}"
    assert entry["parameters"] == cfg["parameters"] == 100_682_496
    assert entry["browser_manifest"] == f"models/{MID}/{cfg['browser']['manifest']}"


@pytest.mark.parametrize("MID", BOTH)
def test_checksums_and_browser_export(MID):
    d, cfg = model_dir(MID), model_config(MID)
    for line in (d / "SHA256SUMS.txt").read_text().splitlines():
        digest, name = line.split("  ")
        assert sha(d / name) == digest, name
    manifest = json.loads((d / cfg["browser"]["manifest"]).read_text())
    assert manifest["source_weights_sha256"] == cfg["weights"]["sha256"]
    assert (
        manifest["total_bytes"]
        == cfg["browser"]["weights_bytes"]
        == sum(s["bytes"] for s in manifest["shards"])
    )
    assert all(s["bytes"] <= 8 * 2**20 for s in manifest["shards"])
    assert manifest["chat"]["system_prompt"] == cfg["chat_format"]["system_prompt"]
    for f in [manifest["tokenizer"], *manifest["shards"]]:
        p = d / "browser" / f["file"]
        assert p.stat().st_size == f["bytes"] and sha(p) == f["sha256"], f["file"]
    decoding = manifest["chat"]["decoding"]
    assert all(
        cfg["sampling_defaults"][k] == decoding[k] for k in ("temperature", "top_k", "rep_penalty")
    )
