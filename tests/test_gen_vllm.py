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
    assert seen == set(V.KINDS)


def test_screen_wants_recall_to_repeat_the_detail_and_drops_sums():
    k = V.Keeper()
    good = line("my cat is called Pickle", "Lovely.", "what is my cat called?", "Your cat is called Pickle.")
    bad = line("my dog is called Rolo", "Lovely.", "what is my dog called?", "I am not sure.")
    assert k.take(good, 4, 2, True)
    assert k.take(bad, 4, 2, True) is None and k.stats["forgot"] == 1
    assert k.take(line("what is 2 + 3?", "It is 5.")) is None


def test_classic_data_calls_itself_boop_2():
    convs = list(boop_classic.generate(4000, seed=3))
    text = json.dumps(convs)
    assert "Boop-1.7" not in text and "ten million" not in text.lower()
    assert all([r for r, _ in c["turns"][:2]] == ["user", "assistant"] for c in convs)
