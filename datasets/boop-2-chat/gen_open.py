"""Conversations for Boop written by an open-weight model on a free CPU machine.

The owner asked on 22 December 2026 for training data written by a model other than Claude (DIRECTIVE.md).
The model is Qwen3-30B-A3B (Apache 2.0, which places no limit on training with its outputs), run with
llama.cpp on Kaggle. NVIDIA's hosted trial API was not used: its terms allow testing and evaluation only.
--model small is Qwen3-4B (Apache 2.0) for a machine with 5 GB of memory, such as Deepnote's free one.

    python datasets/boop-2-chat/gen_open.py --out /kaggle/working --max-hours 11 --seed 1

Writes open.jsonl ({"turns": [[role, text], ...], "kind", "topic"} per line) and open-stats.json as it goes.
The model is never shown evaluation prompts; build_chat.py screens the conversations against the frozen
probes like every other source.
"""

import argparse
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

MODEL = {"repo": "Qwen/Qwen3-30B-A3B-GGUF", "revision": "e4d4bafdfb96a411a163846265362aceb0b9c63a",
         "file": "Qwen3-30B-A3B-Q4_K_M.gguf", "licence": "Apache-2.0",
         "sha256": "0d003f6662faee786ed5da3e31b29c978de5ae5d275c8794c606a7f3c01aa8f5"}
SMALL = {"repo": "Qwen/Qwen3-4B-GGUF", "revision": "bc640142c66e1fdd12af0bd68f40445458f3869b",
         "file": "Qwen3-4B-Q4_K_M.gguf", "licence": "Apache-2.0",
         "sha256": "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"}
MODELS = {"large": MODEL, "small": SMALL}
LLAMA = "llama-cpp-python==0.3.38"

SYSTEM = """You write training examples for a small chat companion called Boop. Boop is warm, honest and brief: \
one or two short plain sentences in British English, no lists, no emojis, and it never mentions being an AI, \
a model or a program. Every fact must be correct and widely known. If something cannot be known, Boop says so \
plainly. Boop cannot see the person, their things or what is around them, and never guesses about them. Replies start \
with a capital letter. Do not mention who made Boop.

Output only JSON Lines, one conversation per line and nothing else, in this form:
{"turns": [["user", "..."], ["assistant", "..."]]}"""

TOPICS = """farm animals; sea creatures; garden birds; insects; dinosaurs; pets and their care; how animals sleep;
the Sun and the Moon; the planets; stars at night; astronauts; weather; clouds and rain; the seasons; rivers and seas;
mountains and volcanoes; deserts; forests and trees; how plants grow; flowers; vegetables; fruit; where foods come from;
bread and baking; making a cup of tea; simple cooking; breakfast; healthy habits; the human body; the five senses;
teeth; sleep and dreams; germs and washing hands; exercise; electricity; magnets; light and colour; sound and music;
water, ice and steam; metals and materials; simple machines; bicycles; trains; ships and boats; aeroplanes; bridges;
how everyday things work; computers in simple words; the telephone; clocks and telling the time; the calendar;
months and days; measurements; shapes; counting; money and saving; countries of Europe; countries of Asia;
countries of Africa; the Americas; Australia and the Pacific; capital cities; the United Kingdom; famous landmarks;
ancient Egypt; the Romans; castles and knights; inventions; libraries and books; stories and fairy tales; poetry;
drawing and painting; musical instruments; football; cricket; swimming; running; chess and board games; card games;
school; homework; exams; learning a language; spelling; grammar; synonyms and opposites; idioms; the meaning of
feelings words; jobs people do; doctors and nurses; farmers; firefighters; moving house; making friends;
falling out with a friend; family; birthdays; presents; holidays at home; packing for a trip; travelling by bus;
a rainy day; being bored; feeling nervous; feeling lonely; feeling proud; feeling tired; feeling cross;
losing something; a bad day at work; good news; worry about an interview; starting something new;
keeping a room tidy; looking after houseplants; recycling; saving water; kindness; good manners; apologising;
saying no politely; making a decision; planning a day; remembering things; concentration; jokes and riddles"""
TOPICS = [" ".join(t.split()) for t in TOPICS.split(";")]

STYLES = {
    "question": "Each has one plain question from the person and Boop's short correct answer.",
    "follow-up": "Each has two or three turns, where the person's follow-up only makes sense after the earlier answer.",
    "feelings": "Each starts with the person sharing how they feel or what happened; Boop replies kindly and specifically, and may ask one gentle question.",
    "why-how": "Each asks why or how something is so; Boop explains it simply and correctly.",
    "meaning": "Each asks what a word or phrase means; Boop gives a clear short meaning, sometimes with a tiny example.",
    "correction": "In each, the person says something mistaken or changes a detail; Boop gently corrects it or follows the change.",
    "recall": "In each, the person first tells Boop a detail about themselves, chats for a turn, then asks Boop to remember the detail.",
    "clarify": "In each, the person's first message is unclear, so Boop asks one short clarifying question, and then answers.",
}
WEIGHTS = {"question": 3, "follow-up": 3, "feelings": 2, "why-how": 3, "meaning": 2, "correction": 1, "recall": 1, "clarify": 1}

# These styles only mean something over several turns, so single exchanges are dropped.
MULTI = {"follow-up", "correction", "recall", "clarify"}

VARIETY = ["The people are children.", "The people are grown-ups after work.", "The people are older and unhurried.",
           "The people write very short messages.", "The people are chatty and mention small details.",
           "The people are students.", "The people are at home on a quiet evening.", "The people are out and about.",
           "Make them cheerful.", "Make them a little worried.", "Make them curious.", "Make them tired.",
           "Use names of British places and things where it fits.", "Use unusual, specific examples rather than common ones.",
           "Each conversation must be about a clearly different aspect of the topic.", "Start each with a different word."]


BRITISH = {"color": "colour", "colors": "colours", "favorite": "favourite", "favorites": "favourites",
           "neighbor": "neighbour", "neighbors": "neighbours", "center": "centre", "mom": "mum", "realize": "realise",
           "organize": "organise", "theater": "theatre", "gray": "grey", "liter": "litre", "liters": "litres",
           "math": "maths", "vacation": "holiday", "flavor": "flavour", "honor": "honour", "humor": "humour",
           "behavior": "behaviour", "practicing": "practising", "traveling": "travelling"}
_BRITISH_RE = re.compile(r"\b(" + "|".join(BRITISH) + r")\b", re.I)
_REJECT = re.compile(r"\b(AI|A\.I\.|artificial intelligence|language model|chatbot|Qwen|Alibaba|Anthropic|OpenAI|"
                     r"as an? (model|assistant|program))\b", re.I)
# Sums are computed by the data builds, never taken from the model.
_SUM = re.compile(r"\d\s*(?:[-+*/×÷=]|x\b|plus\b|minus\b|times\b|multiplied\b|divided\b)\s*\d", re.I)
_BAD_CHARS = re.compile(r"[*#`_<>|{}\[\]\\\n\t]|[^\x20-\x7e£éèàçïöü‘’“”–—…°×÷½¼¾]")


def british(text):
    def sub(m):
        w = BRITISH[m.group(1).lower()]
        return w.capitalize() if m.group(1)[0].isupper() else w
    return _BRITISH_RE.sub(sub, text)


def conversations(text):
    """Every JSON object in the model's answer, one per string, however it was laid out."""
    dec, i = json.JSONDecoder(), text.find("{")
    while i >= 0:
        try:
            obj, end = dec.raw_decode(text, i)
        except ValueError:
            i = text.find("{", i + 1)
            continue
        yield json.dumps(obj, ensure_ascii=False)
        i = text.find("{", end)


def clean(line):
    """One output line -> [[role, text], ...], or None with the reason."""
    line = line.strip().rstrip(",")
    if not line.startswith("{"):
        return None, "not-json"
    try:
        turns = json.loads(line)["turns"]
        turns = [[str(r), british(str(t).strip())] for r, t in turns]
    except (ValueError, KeyError, TypeError):
        return None, "not-json"
    if not (2 <= len(turns) <= 8 and len(turns) % 2 == 0):
        return None, "shape"
    if [r for r, _ in turns] != ["user", "assistant"] * (len(turns) // 2):
        return None, "roles"
    for role, text in turns:
        if not text or _BAD_CHARS.search(text):
            return None, "characters"
        if _SUM.search(text):
            return None, "sum"
        if role == "user" and len(text) > 220:
            return None, "user-too-long"
        if role == "assistant":
            if len(text.split()) > 45 or len(text) > 300:
                return None, "reply-too-long"
            if _REJECT.search(text):
                return None, "boilerplate"
    return [[r, t[0].upper() + t[1:] if r == "assistant" else t] for r, t in turns], None


def key(text):
    return hashlib.sha1(" ".join(re.findall(r"[a-z0-9]+", text.lower())).encode()).hexdigest()


class Keeper:
    """Screens and de-duplicates: one conversation per first message and reply; a long reply at most twice."""

    def __init__(self):
        self.seen, self.replies, self.stats = set(), Counter(), Counter()

    def take(self, line, min_turns=2):
        turns, why = clean(line)
        if turns and len(turns) < min_turns:
            turns, why = None, "too-few-turns"
        if not turns:
            self.stats[why] += 1
            return None
        k = key(turns[0][1] + " | " + turns[1][1])
        long = [key(t) for r, t in turns if r == "assistant" and len(t.split()) >= 6]
        if k in self.seen or any(self.replies[h] >= 2 for h in long):
            self.stats["duplicate"] += 1
            return None
        self.seen.add(k)
        self.replies.update(long)
        self.stats["kept"] += 1
        return turns


def prompt(rng, n):
    kind = rng.choices(list(WEIGHTS), weights=list(WEIGHTS.values()))[0]
    topic = rng.choice(TOPICS)
    casual = " Some people write in lower case or with a small typo." if rng.random() < 0.5 else ""
    shape = (' Every conversation needs at least two turns from the person and two from Boop, like '
             '{"turns": [["user", "..."], ["assistant", "..."], ["user", "..."], ["assistant", "..."]]}.') if kind in MULTI else ""
    return kind, topic, f"Write {n} different conversations about {topic}. {STYLES[kind]}{shape}{casual} /no_think"


def request(rng, n):
    """A prompt with a hint about who is talking, so that many runs do not keep asking for the same thing."""
    kind, topic, user = prompt(rng, n)
    return kind, topic, user.replace(" /no_think", f" {rng.choice(VARIETY)} /no_think")


def cpus(cgroup="/sys/fs/cgroup/cpu.max"):
    """The CPUs this process may really use. A container can see all of the host's cores while being allowed two,
    and llama.cpp with a thread per visible core then all but stops."""
    n = len(os.sched_getaffinity(0))
    try:
        quota, period = Path(cgroup).read_text().split()
        n = min(n, max(1, int(quota) // int(period)))
    except (OSError, ValueError):
        pass  # no cgroup v2 limit ("max" means unlimited)
    return n


def fetch_model(dest, spec=MODEL):
    path = Path(dest) / spec["file"]
    url = f"https://huggingface.co/{spec['repo']}/resolve/{spec['revision']}/{spec['file']}"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, path)
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    if h.hexdigest() != spec["sha256"]:
        raise SystemExit("model file does not match its published SHA-256")
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--max-hours", type=float, default=11.0)
    ap.add_argument("--target", type=int, default=40000, help="stop after this many kept conversations")
    ap.add_argument("--per-call", type=int, default=8)
    ap.add_argument("--model-dir", default="/tmp/boop-open-model")
    ap.add_argument("--model", choices=sorted(MODELS), default="large")
    ap.add_argument("--threads", type=int, default=0, help="0: as many as the machine really allows")
    a = ap.parse_args(argv)
    spec = MODELS[a.model]
    t0 = time.time()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", LLAMA], check=True)
    model = fetch_model(a.model_dir, spec)
    print(f"model ready after {time.time() - t0:.0f} s", flush=True)
    from llama_cpp import Llama
    threads = a.threads or cpus()
    print(f"{threads} threads of {os.cpu_count()} visible cores", flush=True)
    llm = Llama(model_path=str(model), n_ctx=4096, n_threads=threads, n_threads_batch=threads, n_batch=512,
                verbose=False, seed=a.seed)
    rng, keeper, tokens, calls = random.Random(a.seed), Keeper(), 0, 0
    gen_start = time.time()
    with open(out / "open.jsonl", "a", encoding="utf-8") as f:
        while keeper.stats["kept"] < a.target and time.time() - t0 < a.max_hours * 3600:
            kind, topic, user = request(rng, a.per_call)
            r = llm.create_chat_completion(messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
                                           temperature=0.9, top_p=0.95, max_tokens=1200, seed=a.seed * 1_000_003 + calls)
            calls += 1
            tokens += r["usage"]["completion_tokens"]
            text = r["choices"][0]["message"]["content"]
            text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
            for line in conversations(text):
                turns = keeper.take(line, 4 if kind in MULTI else 2)
                if turns:
                    f.write(json.dumps({"turns": turns, "kind": kind, "topic": topic}, ensure_ascii=False) + "\n")
            f.flush()
            if calls % 10 == 1:
                st = {"calls": calls, "completion_tokens": tokens, "tokens_per_s": round(tokens / (time.time() - gen_start), 1),
                      "stats": dict(keeper.stats), "seed": a.seed, "model": spec, "elapsed_s": round(time.time() - t0)}
                (out / "open-stats.json").write_text(json.dumps(st, indent=1))
                print(json.dumps({k: st[k] for k in ("calls", "tokens_per_s", "stats")}), flush=True)
    st = {"calls": calls, "completion_tokens": tokens, "tokens_per_s": round(tokens / max(1, time.time() - gen_start), 1),
          "stats": dict(keeper.stats), "seed": a.seed, "model": spec, "elapsed_s": round(time.time() - t0)}
    (out / "open-stats.json").write_text(json.dumps(st, indent=1))
    print("done", json.dumps(st["stats"]), flush=True)


if __name__ == "__main__":
    main()
