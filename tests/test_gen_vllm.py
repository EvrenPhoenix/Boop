"""The GPU generator's prompts and screen, without a model."""

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "datasets/boop-2-chat"))
import boop_classic  # noqa: E402
import gen_vllm as V  # noqa: E402


def line(*texts):
    return json.dumps({"turns": [[("user", "assistant")[i % 2], t] for i, t in enumerate(texts)]})


def test_every_kind_has_a_prompt():
    rng = random.Random(1)
    seen = {V.request(rng)[0] for _ in range(2000)}
    assert seen == {k for k, (w, _) in V.KINDS.items() if w}
    extra = V.mix_weights("relation:1,statement-check:1,instruction:1")
    asked = [V.request(rng, weights=extra) for _ in range(300)]
    assert {kind for kind, _, _ in asked} == set(extra) and all("Write 8" in p for _, _, p in asked)


def test_screen_wants_recall_to_repeat_the_detail_and_drops_sums():
    k = V.Keeper()
    good = line(
        "my cat is called Pickle", "Lovely.", "what is my cat called?", "Your cat is called Pickle."
    )
    bad = line("my dog is called Rolo", "Lovely.", "what is my dog called?", "I am not sure.")
    assert k.take(good, 4, 2, True)
    assert k.take(bad, 4, 2, True) is None and k.stats["forgot"] == 1
    assert k.take(line("what is 2 + 3?", "It is 5.")) is None


def test_classic_data_calls_itself_boop_2():
    convs = list(boop_classic.generate(4000, seed=3))
    text = json.dumps(convs)
    assert "Boop-1.7" not in text and "ten million" not in text.lower()
    assert all([r for r, _ in c["turns"][:2]] == ["user", "assistant"] for c in convs)


def test_open_chat_can_skip_kinds_and_not_repeat_emotion(tmp_path):
    from collections import Counter
    import build_chat as B

    p = tmp_path / "open.jsonl"
    p.write_text(
        "".join(
            json.dumps(r) + "\n"
            for r in [
                {
                    "kind": "feelings",
                    "turns": [
                        ["user", "I feel so sad today"],
                        ["assistant", "That must feel heavy."],
                    ],
                },
                {
                    "kind": "advice",
                    "turns": [
                        ["user", "I feel worried about my garden"],
                        ["assistant", "Water it in the evening."],
                    ],
                },
            ]
        )
    )
    probe = {"ngrams": set(), "messages": set()}
    screen = B.screen
    B.screen = lambda turns, *a, **k: turns  # the overlap screen has its own tests
    try:
        st = Counter()
        got = B.open_chat([p], probe, st, skip_kinds={"feelings"}, emotion_repeat=False)
        assert [c["turns"][1][1] for c in got] == ["Water it in the evening."]
        assert not got[0]["emotion"] and st["open:skipped-kind"] == 1
        assert [c["emotion"] for c in B.open_chat([p], probe, Counter())] == [True, True]
    finally:
        B.screen = screen


def test_targeted_files_are_kept_apart_from_the_other_conversations(tmp_path):
    import build_chat as B

    for name in ("open.jsonl", "targeted.jsonl"):
        (tmp_path / name).write_text("")
    assert [f.name for f in B.open_files([tmp_path])] == ["open.jsonl"]
    assert [f.name for f in B.open_files([tmp_path], "targeted.jsonl")] == ["targeted.jsonl"]


def test_targeted_screen_wants_the_asked_shape():
    def turns(*texts):
        return [[("user", "assistant")[i % 2], t] for i, t in enumerate(texts)]

    said = ("I can't ride a horse", "Okay", "It is sunny", "Lovely", "Can I ride a horse?")
    assert V.sound("statement-check", turns(*said, "No, you can't ride a horse."))
    assert not V.sound("statement-check", turns(*said, "Yes, you can ride a horse."))
    assert V.sound(
        "relation", turns("Mia gave Ben a kite", "Nice", "Who got the kite?", "Ben got it.")
    )
    assert not V.sound("relation", turns("Who was it?", "Which?", "The cat", "It was the cat."))
    assert not V.sound("recall", turns("I like Spain", "Ok", "What is my dish?", "I don't know."))
    moved = ("I'm moving house", "Exciting", "What street am I moving to?")
    assert not V.sound("recall", turns(*moved, "You're moving to Willow Street."))
    fixed = ("My pet is Pip", "Ok", "Sorry, I meant Pod", "Noted", "What is my pet called?")
    assert V.sound("correction", turns(*fixed, "Your pet is called Pod."))
    assert not V.sound("correction", turns(*fixed, "Your pet is called Pip."))
