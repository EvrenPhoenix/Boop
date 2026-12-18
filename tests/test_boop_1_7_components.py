"""Boop-1.7's components: tokeniser, network, export format version 3 and dataset tooling.

The released weights are tested in test_boop_1_7.py once they exist; these tests need only the code
and the committed tokeniser.
"""

import json
import sys
from pathlib import Path

import pytest
import torch

from boop.bpe import BPETokeniser, normalise, pieces, train_bpe
from boop.export import dequantise_rows, export, quantise_rows
from boop.inference import load_boop
from boop.reference import generate, last_logits
from boop.swiglu import SwiGLUBoop, SwiGLUConfig
from boop.tokeniser import CharTokeniser

ROOT = Path(__file__).resolve().parents[1]
TOKENISER = ROOT / "models/boop-1.7/tokenizer.json"
SHAPE = dict(
    vocab_size=3072,
    block_size=1024,
    n_layer=8,
    n_head=5,
    n_embd=320,
    ff_hidden=864,
    pointer_width=64,
    pointer_strength=16.0,
)


@pytest.fixture(scope="module")
def tok():
    return BPETokeniser.load(TOKENISER)


def test_tokeniser_file_is_the_documented_one():
    import hashlib

    assert (
        hashlib.sha256(TOKENISER.read_bytes()).hexdigest()
        == "d58c78a4171faff74a5388474f67f7e5fc8beea2418cb379e09d2224ada2ae8e"
    )


def test_tokeniser_round_trips_any_text(tok):
    for text in [
        "User: hi!\nBoop: Hello!",
        "Zoë, Siobhán and Đorđe 🐾",
        "47 + 38 = 85",
        "a\tb  c\n\nd",
        "日本語のテキスト",
        "",
    ]:
        assert tok.decode(tok.encode(text)) == normalise(text)
    assert tok.vocab_size == 3072


def test_typographic_punctuation_is_normalised(tok):
    assert tok.encode("it’s “fine” — really…") == tok.encode('it\'s "fine" - really...')


def test_digits_and_newlines_are_single_tokens(tok):
    ids = tok.encode("1234567890")
    assert [tok.token_str(i) for i in ids] == list("1234567890")
    assert tok.encode("\n") == [10] and tok.stoi["\n"] == 10
    assert all(tok.token_str(i) != "\n" or i == 10 for i in tok.encode("a\nb\n\nc"))


def test_names_tokenise_alike_with_and_without_punctuation(tok):
    for name in ["Lirva", "Clover", "Ember", "Mhairi"]:
        bare = tok.encode(" " + name)
        assert tok.encode(f" {name}!")[: len(bare)] == bare
        assert tok.encode(f" {name}.")[: len(bare)] == bare


def test_bpe_training_is_deterministic():
    counts = {p: 1 for p in pieces("the cat sat on the mat with the hat " * 3)}
    counts.update({" the": 9, " cat": 5, " hat": 4})
    a, b = train_bpe(counts, 270), train_bpe(dict(reversed(list(counts.items()))), 270)
    assert a.merges == b.merges


def test_char_loader_dispatches_byte_bpe():
    assert isinstance(CharTokeniser.load(TOKENISER), BPETokeniser)


def test_network_has_the_documented_size():
    m = SwiGLUBoop(SwiGLUConfig(**SHAPE))
    assert m.num_params() == 10_942_209
    assert m.lm_head.weight is m.tok_emb.weight


def test_pointer_head_can_copy_an_unseen_token():
    torch.manual_seed(0)
    m = SwiGLUBoop(SwiGLUConfig(**dict(SHAPE, n_layer=1, block_size=64))).eval()
    idx = torch.tensor([[5, 900, 6, 7]])
    with torch.no_grad():
        base = m.lm_head(m.hidden(idx))[0, -1]
        logits, _ = m(idx)
    added = logits[0, -1] - base
    assert added[900] > 0 and added[5] > 0 and added[1234] == 0


def test_loss_mask_weights_tokens():
    torch.manual_seed(0)
    m = SwiGLUBoop(SwiGLUConfig(**dict(SHAPE, n_layer=1, block_size=32)))
    x = torch.randint(0, 3072, (2, 16))
    y = torch.randint(0, 3072, (2, 16))
    _, full = m(x, y)
    _, same = m(x, y, torch.ones(2, 16))
    assert torch.allclose(full, same)


@pytest.fixture(scope="module")
def tiny(tmp_path_factory):
    torch.manual_seed(17)
    cfg = dict(SHAPE, n_layer=2, block_size=48, architecture="rotary-swiglu-pointer")
    m = SwiGLUBoop(SwiGLUConfig(**cfg))
    d = tmp_path_factory.mktemp("tiny17")
    path = d / "tiny.pt"
    torch.save({"model": m.state_dict(), "config": cfg}, path)
    return path, m


def test_training_checkpoints_without_the_architecture_name_load(tiny, tmp_path):
    path, m = tiny
    ck = torch.load(path, weights_only=False)
    ck["config"].pop("architecture")
    torch.save(ck, tmp_path / "noarch.pt")
    loaded, tok = load_boop(weights=tmp_path / "noarch.pt", tokeniser=TOKENISER)
    assert isinstance(loaded, SwiGLUBoop) and isinstance(tok, BPETokeniser)


@pytest.mark.parametrize("int8", [False, True])
def test_export_format_version_3(tiny, tmp_path, int8):
    path, m = tiny
    man_path, bin_path = export(path, TOKENISER, tmp_path, "tiny", {"id": "tiny"}, int8=int8)
    man = json.loads(man_path.read_text())
    data = bin_path.read_bytes()
    assert man["formatVersion"] == 3 and man["tokenizer"]["type"] == "byte-bpe"
    assert man["weights"]["bytes"] == len(data)
    assert man["weights"]["dtype"] == ("int8+float32" if int8 else "float32")
    state = m.state_dict()
    names = [t["name"] for t in man["tensors"]]
    assert "lm_head.weight" not in names and len(names) == len(state) - 1
    for t in man["tensors"]:
        ref = state[t["name"]].float()
        assert t["offset"] % (1 if t.get("dtype") == "int8" else 4) == 0
        if t.get("dtype") == "int8":
            q = torch.frombuffer(
                bytearray(data[t["offset"] : t["offset"] + t["length"]]), dtype=torch.int8
            )
            rows = t["shape"][0]
            assert t["scaleOffset"] % 4 == 0
            s = torch.frombuffer(
                bytearray(data[t["scaleOffset"] : t["scaleOffset"] + 4 * rows]), dtype=torch.float32
            )
            got = q.view(rows, -1).float() * s[:, None]
            assert torch.allclose(got, dequantise_rows(*quantise_rows(ref)))
            assert (got - ref).abs().max() <= ref.abs().amax() / 127 * 0.51
        else:
            got = torch.frombuffer(
                bytearray(data[t["offset"] : t["offset"] + 4 * t["length"]]), dtype=torch.float32
            )
            assert torch.equal(got.view(t["shape"]), ref)
    # Deterministic: exporting again gives identical bytes.
    _, again = export(path, TOKENISER, tmp_path / "again", "tiny", {"id": "tiny"}, int8=int8)
    assert again.read_bytes() == data


def test_int8_export_refused_for_older_formats(tmp_path):
    from boop.model import Boop, BoopConfig

    cfg = dict(vocab_size=10, block_size=8, n_layer=1, n_head=1, n_embd=8, dropout=0.0, bias=True)
    torch.save({"model": Boop(BoopConfig(**cfg)).state_dict(), "config": cfg}, tmp_path / "old.pt")
    tokp = tmp_path / "tok.json"
    tokp.write_text(json.dumps({"type": "char", "chars": [chr(97 + i) for i in range(10)]}))
    with pytest.raises(ValueError):
        export(tmp_path / "old.pt", tokp, tmp_path, "old", int8=True)


def test_reference_generation_counts_characters_like_the_browser(tiny):
    path, _ = tiny
    m, tok = load_boop(weights=path, tokeniser=TOKENISER)
    out = generate(
        m,
        tok,
        "User: hi\nBoop:",
        max_new_chars=40,
        temperature=0.9,
        top_k=0,
        seed=3,
        stop_at_newline=False,
    )
    assert len(out) <= 40
    assert len(last_logits(m, tok.encode("User: hi\nBoop:"))) == 3072


def test_dataset_split_is_deterministic():
    sys.path.insert(0, str(ROOT / "datasets/boop-1.7/v6"))
    from content.split import split_of

    assert [split_of("name", n) for n in ["Lirva", "Ember", "Clover"]] == [
        split_of("name", n) for n in ["Lirva", "Ember", "Clover"]
    ]
    shares = [split_of("probe", str(i)) for i in range(5000)]
    assert 0.07 < shares.count("test") / 5000 < 0.13 and 0.07 < shares.count("dev") / 5000 < 0.13


def test_committed_probe_files_are_clean():
    audit = json.loads((ROOT / "datasets/boop-1.7/v6/split_check.json").read_text())
    for split in ("dev", "test"):
        assert audit[split]["exact_user_line_in_train"] == []
        assert audit[split]["near_duplicates"] == []
        assert audit[split]["answers_seen_in_train_replies"] == []
    lines = (ROOT / "datasets/boop-1.7/v6/test_probes.jsonl").read_text().splitlines()
    assert len(lines) == audit["test"]["probes"] == 121
