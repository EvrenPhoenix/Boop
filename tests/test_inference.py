"""Generation is deterministic and the reference sampler agrees with the PyTorch model and the browser fixtures."""

import pytest
import torch

from boop.inference import chat_prompt, complete
from boop.reference import Mulberry32, generate, last_logits, sample


def test_chat_prompt_format():
    assert (
        chat_prompt([("hi", "Boop!")], "who made you?")
        == "User: hi\nBoop: Boop!\nUser: who made you?\nBoop:"
    )


def test_greedy_reference_matches_pytorch_generate(boop1):
    """Inside the 256-character window both paths are the same computation."""
    model, tok = boop1
    prompt = chat_prompt([], "who made you?")
    ref = generate(model, tok, prompt, 80, temperature=0, top_k=0)
    torch_greedy = complete(model, tok, prompt, max_new_chars=80, temperature=0)
    assert ref == torch_greedy
    assert "Evren" in ref


def test_seeded_sampling_is_repeatable(boop1):
    model, tok = boop1
    prompt = chat_prompt([], "tell me a joke")
    a = generate(model, tok, prompt, 60, temperature=0.7, top_k=15, seed=123)
    b = generate(model, tok, prompt, 60, temperature=0.7, top_k=15, seed=123)
    assert a == b


def test_pytorch_sampling_is_repeatable_with_a_seed(boop1):
    model, tok = boop1
    prompt = chat_prompt([], "hello!")
    assert complete(model, tok, prompt, 60, seed=5) == complete(model, tok, prompt, 60, seed=5)


def test_mulberry32_matches_the_browser(parity_fixtures):
    for seed, values in parity_fixtures["mulberry32"].items():
        r = Mulberry32(int(seed))
        assert [r.next() for _ in values] == values


def test_top_k_one_is_greedy():
    logits = [0.2, 1.5, -3.0, 1.4]
    assert all(sample(logits, 1.0, 1, Mulberry32(s)) == 1 for s in range(20))


@pytest.mark.parametrize("index", range(5))
def test_parity_fixtures_still_hold(boop1, parity_fixtures, index):
    """The browser's expected outputs (web/tests/fixtures) still come from these weights."""
    model, tok = boop1
    case = parity_fixtures["cases"][index]
    ids = tok.encode(case["prompt"])[-model.cfg.block_size :]
    worst = max(abs(a - b) for a, b in zip(last_logits(model, ids), case["logits"]))
    assert worst < 1e-4
    greedy = generate(
        model,
        tok,
        case["prompt"],
        case["max_new_chars"],
        temperature=0,
        top_k=0,
        stop_at_newline=case["stop_at_newline"],
    )
    assert greedy == case["greedy"]
    s = case["sampled"][0]
    assert (
        generate(
            model,
            tok,
            case["prompt"],
            case["max_new_chars"],
            temperature=s["temperature"],
            top_k=s["top_k"],
            seed=s["seed"],
            stop_at_newline=case["stop_at_newline"],
        )
        == s["text"]
    )
