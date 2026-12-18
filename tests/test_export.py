"""The browser weights are an exact, reproducible export of the released PyTorch weights."""

import json
import struct

import torch

from boop.export import export
from conftest import sha256


def test_export_is_byte_identical_to_the_committed_files(tmp_path, boop1_dir, boop1_config):
    committed = json.loads((boop1_dir / "browser/boop-1.manifest.json").read_text())
    man, binf = export(
        boop1_dir / "boop-1.pt",
        boop1_dir / "tokenizer.json",
        tmp_path,
        "boop-1",
        committed["model"],
    )
    assert (
        sha256(binf)
        == sha256(boop1_dir / "browser/boop-1.weights.bin")
        == committed["weights"]["sha256"]
    )
    assert json.loads(man.read_text()) == committed
    assert committed["source"]["sha256"] == boop1_config["weights"]["sha256"]


def test_browser_weights_hold_every_parameter_once(boop1, boop1_dir):
    model, _ = boop1
    manifest = json.loads((boop1_dir / "browser/boop-1.manifest.json").read_text())
    data = (boop1_dir / "browser" / manifest["weights"]["file"]).read_bytes()
    assert len(data) == 4 * model.num_params() == manifest["weights"]["bytes"]
    state = model.state_dict()
    for t in manifest["tensors"]:
        values = struct.unpack_from(f"<{t['length']}f", data, t["offset"])
        assert torch.equal(torch.tensor(values).view(t["shape"]), state[t["name"]]), t["name"]
