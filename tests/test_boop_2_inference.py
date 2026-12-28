"""The local Boop 2 sampler, on a tiny random model: the cache must change nothing, and long chats must trim."""

import pytest
import torch

from boop import model2
from boop.inference2 import bounded_prompt, generate_ids
from boop.reference import Mulberry32, sample

TINY = model2.Config(vocab=64, width=32, layers=2, heads=2, head_dim=16, ffn=48, context=48)


@pytest.fixture(scope="module")
def tiny():
    m = model2.Boop2(TINY)
    m.reset_parameters(seed=7)
    return m.eval()


def full_recompute(model, ids, n, temperature, top_k, seed, penalty, exempt):
    """The same rules without a cache: every step reads the whole sequence again."""
    rng, ids, out = Mulberry32(seed), list(ids), []
    for _ in range(n):
        x = torch.tensor([ids])
        with torch.no_grad():
            row = model(x, torch.arange(len(ids))[None], torch.ones_like(x))[0, -1].tolist()
        for i in set(out) - exempt:
            row[i] = row[i] / penalty if row[i] > 0 else row[i] * penalty
        nxt = sample(row, temperature, top_k, rng)
        out.append(nxt)
        if len(ids) >= model.c.context - 1:
            break
        ids.append(nxt)
    return out


@pytest.mark.parametrize("temperature,penalty", [(0.0, 1.0), (0.8, 1.3)])
def test_cached_generation_matches_full_recompute(tiny, temperature, penalty):
    prompt, exempt = [2, 9, 10, 11, 5, 3, 12], frozenset({9, 10})
    got = list(generate_ids(tiny, prompt, 20, temperature, 8, 123, penalty, exempt, stop_ids=()))
    assert got == full_recompute(tiny, prompt, 20, temperature, 8, 123, penalty, exempt)


def test_generation_stops_at_the_context_limit(tiny):
    got = list(generate_ids(tiny, list(range(6, 46)), 100, 0.0, 1, 1, stop_ids=()))
    assert len(got) == TINY.context - 40  # the prompt is 40 tokens and one position is kept free


class WordTokeniser:
    def chat(self, turns):
        return [0 for _, text in turns for _ in text.split()], None


def test_long_chats_drop_whole_earliest_exchanges():
    turns = [
        ("user", "a b c"),
        ("assistant", "d e f"),
        ("user", "g h i"),
        ("assistant", "j k l"),
        ("user", "m"),
    ]
    assert len(bounded_prompt(WordTokeniser(), turns, 100, 10)) == 13
    assert (
        len(bounded_prompt(WordTokeniser(), turns, 18, 10)) == 7
    )  # the first exchange goes, both halves
    assert len(bounded_prompt(WordTokeniser(), turns, 12, 10)) == 1
