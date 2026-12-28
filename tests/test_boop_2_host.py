"""Host-side checks for Boop 2's data, tokeniser, loader, optimiser and checkpoint code.

These use small fixtures, not Boop 2's weights: no Boop 2 training or evaluation runs here.
Shared training-system checks are in tests/test_training_system.py; live device checks run in
training/gpu/backend.py and training/tpu/backend.py (device_check) on the accelerators only.
"""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "datasets/boop-2"))

tokenizers = pytest.importorskip("tokenizers")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_parameter_count_matches_design():
    from boop.model2 import EXPECTED_PARAMETERS, Boop2, assert_design

    assert assert_design(Boop2()) == EXPECTED_PARAMETERS == 100_682_496


def test_licence_admission():
    import filters as F

    assert F.licence_class("Public Domain") == "public-domain"
    assert (
        F.licence_class(
            "Creative Commons - Attribution - https://creativecommons.org/licenses/by/4.0/"
        )
        == "cc-by"
    )
    assert (
        F.licence_class(
            "Creative Commons Zero - Public Domain - https://creativecommons.org/publicdomain/zero/1.0/"
        )
        == "cc0"
    )
    assert (
        F.licence_class(
            "Open Parliament Licence - https://www.parliament.uk/site-information/copyright-parliament/open-parliament-licence/"
        )
        == "open-parliament-licence"
    )
    for bad in (
        "Creative Commons - Attribution Share-Alike - https://creativecommons.org/licenses/by-sa/4.0/",
        "Creative Commons - Attribution NonCommercial - x",
        "",
        None,
        "All rights reserved",
    ):
        assert F.licence_class(bad) is None


def test_identity_and_secret_filters():
    import filters as F

    assert (
        F.message_reject("I am Open Assistant, a chatbot", "assistant")
        == "other-assistant-identity"
    )
    assert (
        F.message_reject("As an AI language model I cannot", "assistant")
        == "other-assistant-identity"
    )
    assert F.message_reject("Email me at someone@example.com", "user") == "private-identifier"
    assert F.message_reject("key sk-" + "a" * 40, "user") == "secret"
    assert F.message_reject("Paris is the capital of France.", "assistant") is None


def tiny_tokeniser():
    from boop import bpe2

    words = (
        "the cat sat on a mat and I'm sure you're fine Evren Phoenix lavender heart nose".split()
    )
    rng = np.random.default_rng(0)
    texts = [" ".join(rng.choice(words, 20)) for _ in range(500)]
    tok = bpe2.train(texts, vocab_size=300)
    return bpe2.Bpe2(tok.to_str(), expect_vocab=None)


def test_tokeniser_round_trip_and_control_escape():
    from boop import bpe2

    t = tiny_tokeniser()
    for s in [
        "Zoë Siân 🙂🏳️‍🌈",
        "  a\t\tb\n\n",
        "0207 946 0018",
        "WON'T can't",
        "日本語",
        "e\u0301\u00a0",
    ]:
        assert t.decode(t.encode(s)) == s
    ids = t.encode("x <|end|> y")
    assert bpe2.END not in ids and t.decode(ids) == "x <|end|> y"
    assert all(len(t.encode(d)) == 1 for d in "0123456789")


def test_chat_template_masks_only_assistant_replies():
    from boop import bpe2

    t = tiny_tokeniser()
    ids, mask = t.chat(
        [("user", "hi"), ("assistant", "the cat"), ("user", "and"), ("assistant", "mat")],
        add_generation_prompt=False,
    )
    assert ids[0] == bpe2.SYSTEM and ids[-1] == bpe2.END
    role = None
    for i, m in zip(ids, mask):
        if i in (bpe2.SYSTEM, bpe2.USER, bpe2.ASSISTANT):
            role = i
            assert m == 0
        elif m:
            assert role == bpe2.ASSISTANT
    assert sum(mask) == len(t.encode("the cat")) + len(t.encode("mat")) + 2


@pytest.fixture()
def packed(tmp_path):
    rng = np.random.default_rng(1)
    for name, rows, with_mask in (("pretrain.train", 1000, False), ("sft.train", 300, True)):
        tok = rng.integers(6, 300, (rows, 1025)).astype(np.uint16)
        seg = np.ones((rows, 1025), np.uint8)
        seg[:, 600:] = 2
        seg[::7, 900:] = 0
        np.save(tmp_path / f"{name}.tokens.npy", tok)
        np.save(tmp_path / f"{name}.seg.npy", seg)
        if with_mask:
            np.save(
                tmp_path / f"{name}.mask.npy", (rng.random((rows, 1025)) < 0.4).astype(np.uint8)
            )
    return tmp_path


def test_order_partition_and_global_normalisation(packed):
    from training.common import data as data2

    plan = json.loads((ROOT / "configs/models/boop-2.json").read_text())["training"]
    arrays = {n: data2.Arrays(packed, n) for n in ("pretrain.train", "sft.train")}
    order = data2.PhaseOrder(plan["phases"][1], arrays, 5, 128)
    assert order.updates == (300 * 3) // 96
    world, total, rows = 8, 0.0, []
    for r in range(world):
        mbs, meta = data2.update_batches(arrays, order, 2, r, world, 2)
        rows += meta["rows"]
        for b in mbs:
            total += float(b["w"].sum())
            assert b["ids"].shape == (8, 1024) and b["pos"].dtype == np.int32
    assert len(rows) == len(set(rows)) == 128
    # weights over all ranks sum to world size, so averaging gives sum(ce) / global_valid
    assert abs(total - world) < 1e-3
    # same order regardless of world size: rows of update 2 are identical for 4 ranks
    rows4 = []
    for r in range(4):
        rows4 += data2.update_batches(arrays, order, 2, r, 4, 4)[1]["rows"]
    assert rows4 == rows


def test_cross_segment_and_padding_targets_are_masked():
    from training.common import data as data2

    seg = np.array([[1, 1, 1, 2, 2, 0, 0]])
    msk = np.ones_like(seg)
    v = data2.valid_targets(seg, msk)
    assert v.tolist() == [[True, True, False, True, False, False]]


def test_adamw_matches_torch():
    from training.common import optim as xt

    torch.manual_seed(0)
    lin = torch.nn.Linear(4, 3, bias=False)
    ref = torch.nn.Linear(4, 3, bias=False)
    ref.load_state_dict(lin.state_dict())
    ours = xt.AdamW(lin, (0.9, 0.95), 1e-8, 0.1)
    theirs = torch.optim.AdamW(
        ref.parameters(), lr=1e-2, betas=(0.9, 0.95), eps=1e-8, weight_decay=0.1
    )
    for _ in range(5):
        g = torch.randn(3, 4)
        lin.weight.grad = g.clone()
        ref.weight.grad = g.clone()
        ours.step(torch.tensor(ours.hyper(1e-2)))
        theirs.step()
    assert torch.allclose(lin.weight, ref.weight, atol=1e-6)


def test_lr_schedule():
    from training.common import optim as xt

    ph = {"peak_lr": 3e-4, "warmup_updates": 400, "final_lr_fraction": 0.1}
    assert xt.lr_at(ph, 0, 10000) == pytest.approx(3e-4 / 400)
    assert xt.lr_at(ph, 399, 10000) == pytest.approx(3e-4)
    assert xt.lr_at(ph, 9999, 10000) == pytest.approx(3e-5, rel=1e-3)


def test_checkpoint_integrity_and_fallback(tmp_path):
    from training.common import checkpoint as ckpt

    fp = {"recipe_sha256": "a", "tokenizer_sha256": "b", "data_sha256": "c", "model": "boop-2"}

    def st(u):
        return {
            "model": {"w": torch.full((3,), float(u))},
            "optimizer": {"m": 1},
            "progress": {"phase_index": 0, "update": u},
        }

    for u in (1, 2, 3):
        ckpt.save(st(u), tmp_path, 0, u, fp, keep=2)
    assert sorted(p.name for p in tmp_path.glob("*.pt")) == [
        "ckpt-p0-u000002.pt",
        "ckpt-p0-u000003.pt",
    ]
    p = tmp_path / "ckpt-p0-u000003.pt"
    b = bytearray(p.read_bytes())
    b[200] ^= 0xFF
    p.write_bytes(bytes(b))
    s, m = ckpt.load_best_available([tmp_path], fp, log=lambda *a: None)
    assert m["progress"]["update"] == 2 and float(s["model"]["w"][0]) == 2.0
    s, m = ckpt.load_best_available(
        [tmp_path], dict(fp, tokenizer_sha256="other"), log=lambda *a: None
    )
    assert s is None


def test_eval_generation_loop_and_scoring():
    """eval2.generate with a stand-in adapter: greedy stops at the stop id, limits hold, and seeded
    sampling is reproducible. (The real models only run on the TPU.)"""
    ev = load(ROOT / "evaluations/boop-2/eval2.py", "eval2")

    class Fake:
        stop = {5}
        name = "fake"

        def last_logits(self, ids, lens):
            out = np.zeros((ids.shape[0], 16), np.float32)
            for r in range(ids.shape[0]):
                last = ids[r, lens[r] - 1]
                out[r, (last + 1) % 16] = 5.0  # count upwards; 5 is the stop id
                out[r, 9] = 4.5
            return out

        def decode(self, ids):
            return " ".join(map(str, ids))

        def piece_chars(self, i):
            return len(str(i)) + 1

    jobs = [
        {"prompt": [1, 2], "seed": None},
        {"prompt": [6], "seed": None},
        {"prompt": [7], "seed": 3},
        {"prompt": [7], "seed": 3},
    ]
    out = ev.generate(Fake(), jobs)
    assert out[0] == "3 4"  # stops before 5
    assert (
        len(out[1].split()) == ev.MAX_NEW or len(out[1]) <= ev.MAX_CHARS
    )  # never stops: bounded by the limits
    assert out[2] == out[3]  # same seed, same reply
    import score

    probe = {"all": ["cat"], "any": [], "none": ["dog"], "re": [], "nre": []}
    assert score.passes("My cat is fine", probe)[0] and not score.passes("cats and dogs", probe)[0]


def test_owner_material_checker(tmp_path):
    """Format, screening and probe-overlap checks for owner-written material (fixture text is
    placeholder plumbing only, never training data)."""
    sys.path.insert(0, str(ROOT / "datasets/boop-2-chat"))
    import owner_material as OM
    import filters as F

    assert F.message_reject("I'm an AI that Evren made", "assistant") == "other-assistant-identity"
    assert F.message_reject("I'm an AI that Evren made", "assistant", owner=True) is None
    assert F.message_reject("I am ChatGPT", "assistant", owner=True) == "other-assistant-identity"
    good = "=== identity\nU: test line one\nB: test reply one\n\n=== recall\nU: test line two\nB: test reply two\nU: test line three\nB: test reply three\n"
    f = tmp_path / "m.txt"
    f.write_text(good)
    assert OM.main(["convert", str(f), "--out", str(tmp_path / "m.jsonl")]) == 0
    rows = [json.loads(x) for x in (tmp_path / "m.jsonl").read_text().splitlines()]
    assert [r["tag"] for r in rows] == ["identity", "recall"] and rows[1]["turns"][2] == [
        "user",
        "test line three",
    ]
    probe = {"messages": {F.norm_key("test line one").hex()}, "shingles": set()}
    convs, errs = OM.parse(good)
    e, w, st = OM.check(convs, probe)
    assert (
        not errs
        and any("evaluation item" in m for _, m in e)
        and st["recall"]["conversations"] == 1
    )
    bad = "=== nonsense\nB: starts with Boop\nB: twice\n"
    convs, errs = OM.parse(bad)
    e, _, _ = OM.check(convs, {"messages": set(), "shingles": set()})
    assert errs and any("start with U:" in m for _, m in e)
    convs, _ = OM.parse("U: a\nB: my favorite thing\n")
    _, w, _ = OM.check(convs, {"messages": set(), "shingles": set()})
    assert any("American" in m for _, m in w)


def test_cpt_builder_end_to_end(tmp_path, monkeypatch):
    """The round-two continued-pre-training builder on tiny fake inputs: licence admission, the focus
    rule, the first build's splits, OpenStax hash checks, packing and the manifest."""
    import gzip
    import hashlib
    import subprocess
    from boop import bpe2

    raw, base, ox, out = (tmp_path / d for d in ("raw", "base", "ox", "out"))
    para = (
        "The river flows to the sea and the rain falls on the hills. Plants need water and light to grow. "
        "A day has hours and a week has days. The moon goes round the earth. "
    )
    texts = [para * 8 + f" Item {i}." for i in range(40)]
    first = {"sources": {}}
    srcs = {
        "libretexts": "common-pile/libretexts_filtered",
        "pressbooks": "common-pile/pressbooks_filtered",
        "oercommons": "common-pile/oercommons_filtered",
        "news": "common-pile/news_filtered",
        "foodista": "common-pile/foodista_filtered",
    }
    for k, (src, ds) in enumerate(srcs.items()):
        d = raw / ds.replace("/", "__")
        d.mkdir(parents=True)
        p = d / "part.jsonl.gz"
        with gzip.open(p, "wt") as f:
            for i, t in enumerate(texts):
                lic = (
                    "Creative Commons - Attribution - https://creativecommons.org/licenses/by/4.0/"
                    if i % 5
                    else "CC BY-NC-SA 4.0"
                )
                f.write(
                    json.dumps(
                        {
                            "text": t + f" {src}",
                            "metadata": {
                                "license": lic,
                                "title": f"T{i}",
                                "url": f"https://x/{src}/{i}",
                            },
                        }
                    )
                    + "\n"
                )
        first["sources"][ds] = {
            "revision": "r",
            "files": [
                {"path": "part.jsonl.gz", "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            ],
        }
    (tmp_path / "first.json").write_text(json.dumps(first))
    mod = (
        "<document><title>Motion</title><content><para>" + para * 4 + "</para>"
        "<para>Speed is <m:math><m:mi>d</m:mi><m:mo>/</m:mo><m:mi>t</m:mi></m:math>.</para></content></document>"
    )
    (ox / "openstax__t").mkdir(parents=True)
    (ox / "openstax__t" / "modules__m1__index.cnxml").write_text(mod)
    spec = {
        "openstax/t": {
            "revision": "r",
            "url": "u",
            "raw_base": "unused",
            "licence": "CC-BY-4.0",
            "licence_evidence": "e",
            "attribution": "a",
            "files": [
                {
                    "path": "modules/m1/index.cnxml",
                    "sha256": hashlib.sha256(mod.encode()).hexdigest(),
                }
            ],
        }
    }
    (tmp_path / "ox.json").write_text(json.dumps(spec))
    base.mkdir()
    tok = bpe2.Bpe2(bpe2.train([para] * 50, vocab_size=300).to_str(), expect_vocab=None)
    (base / "tokenizer.json").write_text(tok.tok.to_str())
    sha = hashlib.sha256((base / "tokenizer.json").read_bytes()).hexdigest()
    packed = {}
    for name, n in (("pretrain.train", 10), ("heldout.dev.alpha", 3), ("sft.dev", 4)):
        np.save(base / f"{name}.tokens.npy", np.full((n, 1025), 7, np.uint16))
        np.save(base / f"{name}.seg.npy", np.ones((n, 1025), np.uint8))
        packed[name] = {"rows": n}
    (base / "manifest.json").write_text(
        json.dumps(
            {
                "seq": 1025,
                "tokenizer": {"sha256": sha},
                "round_trip_ok": True,
                "token_bytes": [1] * 300,
                "packed": packed,
            }
        )
    )
    probe = tmp_path / "probe.json"
    env = dict(__import__("os").environ, PYTHONPATH=f"{ROOT}:{ROOT / 'src'}")
    r = subprocess.run(
        [
            sys.executable,
            str(ROOT / "datasets/boop-2-cpt/build_cpt.py"),
            "--raw",
            str(raw),
            "--base",
            str(base),
            "--openstax-raw",
            str(ox),
            "--out",
            str(out),
            "--work",
            str(tmp_path / "w"),
            "--first-sources",
            str(tmp_path / "first.json"),
            "--openstax-spec",
            str(tmp_path / "ox.json"),
            "--replay-rows",
            "6",
        ],
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
    )
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    man = json.loads((out / "manifest.json").read_text())
    summ = json.loads((out / "build-summary.json").read_text())
    st = summ["filter_stats"]
    assert st["libretexts:rejected:licence"] == 8  # the BY-NC-SA records
    assert man["packed"]["cpt.train"]["by_source_tokens"]["openstax"] > 0
    assert (
        man["packed"]["replay.train"]["rows"] == 6
        and man["packed"]["heldout.dev.alpha"]["rows"] == 3
    )
    t = np.load(out / "cpt.train.tokens.npy")
    assert t.shape[1] == 1025 and (t[:, 0] == bpe2.EOT).any()
    assert (
        "d / t" in __import__("build_cpt").cnxml_text(mod)
        if str(ROOT / "datasets/boop-2-cpt") in sys.path
        else True
    )
    sums = (out / "SHA256SUMS.txt").read_text()
    assert "cpt.train.tokens.npy" in sums and "manifest.json" in sums


def test_phase_b_chat_builder_additions(tmp_path):
    """SQuAD reading conversations, the reply-length cap, versioned system prompts and the guard that keeps
    Claude's illustrative conversation out of owner material (fixture text is plumbing only)."""
    pa = pytest.importorskip("pyarrow")
    import pyarrow.parquet as pq

    sys.path.insert(0, str(ROOT / "datasets/boop-2-chat"))
    sys.path.insert(0, str(ROOT / "src"))
    import build_chat as B
    import filters as F
    from boop import bpe2
    from collections import Counter

    assert (
        bpe2.SYSTEM_PROMPTS["v1"] == bpe2.SYSTEM_PROMPT
        and "Evren Phoenix" in bpe2.SYSTEM_PROMPTS["v2"]
    )
    name = "rajpurkar/squad_v2"
    raw = tmp_path / "raw"
    rows = []
    for k in range(6):
        ctx = f"Passage number {k} says that the tower in town {k} was built in year {1800 + k} by masons."
        for j in range(4):
            ans = {"text": [] if j == 3 else [f"{1800 + k}"], "answer_start": [] if j == 3 else [0]}
            rows.append(
                {
                    "id": f"q{k}-{j}",
                    "title": "t",
                    "context": ctx,
                    "question": f"Question {j} about tower {k}?",
                    "answers": ans,
                }
            )
    for split in ("train", "validation"):
        p = B.path_of(raw, name, f"squad_v2/{split}-00000-of-00001.parquet")
        p.parent.mkdir(parents=True, exist_ok=True)
        pq.write_table(pa.Table.from_pylist(rows), p)
    sources = {
        "sources": {
            name: {
                "files": [
                    {"path": f"squad_v2/{s}-00000-of-00001.parquet"}
                    for s in ("train", "validation")
                ]
            }
        }
    }
    st = Counter()
    probe = {"messages": set(), "shingles": set()}
    convs = B.squad(raw, sources, probe, st, "SYS")
    assert len(convs) == 12 and {c["split"] for c in convs} == {"train", "dev"}
    for c in convs:
        assert 1 <= len(c["turns"]) // 2 <= 3 and c["turns"][-1][0] == "assistant"
        replies = [t for r, t in c["turns"] if r == "assistant"]
        assert all(t == B.SQUAD_NO_ANSWER or t.endswith(".") for t in replies)
        if "system" in c:
            assert c["system"].startswith("SYS\n\nPassage") and not c["turns"][0][1].startswith(
                "Passage"
            )
        else:
            assert c["turns"][0][1].startswith("Passage") and "\n\nQuestion" in c["turns"][0][1]
    assert any("system" in c for c in convs) and any("system" not in c for c in convs)
    long = {
        "source": "oasst",
        "turns": [
            ("user", "a"),
            ("assistant", "short reply"),
            ("user", "b"),
            ("assistant", " ".join(["w"] * 30)),
        ],
        "split": "train",
        "keep": "end",
    }
    capped = B.cap_reply_words([long], 10, st)
    assert (
        capped[0]["turns"] == [("user", "a"), ("assistant", "short reply")]
        and st["oasst:cut:assistant:over-10-words"] == 1
    )
    assert B.cap_reply_words([dict(long, turns=long["turns"][2:])], 10, st) == []
    assert F.copies_illustration(
        "Sea otters hold hands while they sleep so they don't drift apart."
    )
    assert not F.copies_illustration("My cat likes the rain more than I expected")
    import owner_material as OM

    convs, errs = OM.parse(
        "=== identity\nU: tell me something\nB: I can't see the news from here, so I honestly don't know.\n"
    )
    e, _, _ = OM.check(convs, probe)
    assert any("illustrative conversation" in m for _, m in e)


def test_boop_voice_material_passes_the_build_screens():
    """Boop's own conversations (written by Claude at the owner's request, 21 December 2026) are deterministic, cover
    every section, and pass the same screens as owner material: no exact or 8-word overlap with the frozen evaluation
    probes, no rejected reply, no copy of the PERSONALITY.md illustration, no American spelling."""
    import json
    import sys

    root = Path(__file__).resolve().parents[1]
    for p in (root / "datasets/boop-2-chat", root / "datasets/boop-2"):
        sys.path.insert(0, str(p))
    import boop_voice
    import build_chat as B
    import filters as F
    import owner_material as O

    a, b = boop_voice.generate(1500, 7), boop_voice.generate(1500, 7)
    assert a == b and len(a) == 1500
    assert {c["tag"] for c in a} == {"identity", "empathy", "recall", "unknown", "everyday"}
    probe = O.load_probe()
    for c in a:
        turns = c["turns"]
        assert turns[0][0] == "user" and turns[-1][0] == "assistant"
        for role, text in turns:
            assert not F.copies_illustration(text), text
            assert not O.AMERICAN.search(text), text
            if role == "user":
                assert B.user_problem(text, probe) is None, text
            else:
                assert B.reply_problem(text, owner=True) is None, text
    assert json.dumps(a[0])


def test_boop_voice_version_2_sections_and_sums():
    """Version 2 adds sums (answers computed, so they must be right), meanings, facts, clarifying questions, names and
    made-up entities; it stays clear of the evaluation probes apart from rare coincidental sums, which the build drops."""
    import re
    import sys

    root = Path(__file__).resolve().parents[1]
    for p in (root / "datasets/boop-2-chat", root / "datasets/boop-2"):
        sys.path.insert(0, str(p))
    import boop_voice
    import build_chat as B
    import filters as F
    import owner_material as O

    v1 = boop_voice.generate(300, 5)
    assert boop_voice.generate(300, 5, version=1) == v1
    convs = boop_voice.generate(4000, 11, version=2)
    assert {c["tag"] for c in convs} == {
        "identity",
        "empathy",
        "recall",
        "unknown",
        "everyday",
        "maths",
        "facts",
        "meaning",
        "clarify",
    }
    probe, overlap, users = O.load_probe(), 0, 0
    for c in convs:
        for role, text in c["turns"]:
            assert not F.copies_illustration(text), text
            if role == "user":
                users += 1
                overlap += B.user_problem(text, probe) is not None
            else:
                assert B.reply_problem(text, owner=True) is None, text
        if c["tag"] == "maths":
            q, a = c["turns"][-2][1], c["turns"][-1][1]
            m = re.fullmatch(r"What's (\d+) (plus|minus|times|divided by) (\d+)\?", q)
            if m:
                x, op, y = int(m.group(1)), m.group(2), int(m.group(3))
                want = {
                    "plus": x + y,
                    "minus": x - y,
                    "times": x * y,
                    "divided by": x // max(y, 1),
                }[op]
                assert re.search(rf"\b{want}\b", a), (q, a)
    assert overlap <= users // 1000


def test_open_model_conversations_are_screened_and_deduplicated():
    """The generator keeps only short, clean, alternating turns; no model talk, markdown or emojis."""
    import json
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "datasets/boop-2-chat"))
    import gen_open as G

    k = G.Keeper()

    def line(*turns):
        return json.dumps({"turns": [list(t) for t in turns]})

    good = line(
        ("user", "what colour is a ripe lemon?"),
        ("assistant", "A ripe lemon is a bright yellow color."),
    )
    assert k.take(good)[1][1] == "A ripe lemon is a bright yellow colour."
    assert k.take(good) is None  # the same again
    for bad in (
        "Here are the conversations:",
        line(("assistant", "Hello."), ("user", "hi")),
        line(("user", "hi")),
        line(("user", "who are you?"), ("assistant", "I am an AI language model.")),
        line(("user", "hi"), ("assistant", "Hello \U0001f600")),
        line(("user", "hi"), ("assistant", "**Hello** there.")),
        line(("user", "hi"), ("assistant", "word " * 60)),
        line(("user", "what is 7 times 8?"), ("assistant", "54.")),
    ):
        assert k.take(bad) is None
    assert k.stats["kept"] == 1
    kind, topic, text = G.prompt(__import__("random").Random(1), 8)
    assert kind in G.STYLES and topic in G.TOPICS and topic in text


def test_open_model_conversations_enter_the_chat_build(tmp_path):
    import collections
    import json
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "datasets/boop-2-chat"))
    import build_chat as B

    (tmp_path / "a").mkdir()
    rows = [
        {"turns": [["user", "what colour is grass?"], ["assistant", "Grass is usually green."]]}
    ] * 2
    (tmp_path / "a" / "open.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    files = B.open_files([str(tmp_path)])
    st = collections.Counter()
    got = B.open_chat(files, {"shingles": set(), "messages": set()}, st)
    assert [c["source"] for c in got] == ["open"] and got[0]["turns"][1][0] == "assistant"


def test_open_model_run_writes_only_what_passes(tmp_path, monkeypatch):
    """main() end to end with a stand-in model: any JSON layout is read, multi-turn styles need several turns."""
    import json
    import sys
    import types
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "datasets/boop-2-chat"))
    import gen_open as G

    one = '{"turns": [["user", "hi there"], ["assistant", "hello to you."]]}'
    two = (
        '{"turns": [["user", "name a big cat"], ["assistant", "A lion."],\n'
        ' ["user", "and a small one?"], ["assistant", "An ocelot."]]}'
    )

    class Llama:
        def __init__(self, **kw):
            pass

        def create_chat_completion(self, **kw):
            text = f"<think>\n</think>\nHere you go:\n```json\n1. {one}\n{two}\n```"
            return {"usage": {"completion_tokens": 10}, "choices": [{"message": {"content": text}}]}

    monkeypatch.setitem(sys.modules, "llama_cpp", types.SimpleNamespace(Llama=Llama))
    monkeypatch.setattr(G.subprocess, "run", lambda *a, **k: None)
    monkeypatch.setattr(G, "fetch_model", lambda d, spec: Path(d) / spec["file"])
    monkeypatch.setattr(G, "WEIGHTS", {"question": 1})
    G.main(["--out", str(tmp_path), "--target", "2", "--max-hours", "0.001"])
    rows = [json.loads(x) for x in (tmp_path / "open.jsonl").read_text().splitlines()]
    assert [len(r["turns"]) for r in rows] == [2, 4] and rows[0]["turns"][1][1] == "Hello to you."
    assert G.Keeper().take(one, 4) is None
    import random

    _, _, user = G.request(random.Random(3), 4)
    assert user.endswith(" /no_think") and any(v in user for v in G.VARIETY)
    (tmp_path / "cpu.max").write_text("100000 100000\n")
    assert G.cpus(tmp_path / "cpu.max") == 1 and G.cpus(tmp_path / "absent") >= 1
    G.main(
        [
            "--out",
            str(tmp_path / "small"),
            "--model",
            "small",
            "--target",
            "1",
            "--max-hours",
            "0.001",
        ]
    )
    assert (
        json.loads((tmp_path / "small" / "open-stats.json").read_text())["model"]["file"]
        == "Qwen3-4B-Q4_K_M.gguf"
    )
