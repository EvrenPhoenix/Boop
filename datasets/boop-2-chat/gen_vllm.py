"""Conversations for Boop written by an open-weight model on a GPU, many at a time, with vLLM.

The owner asked on 27 December 2026 for more generated conversations and for the Kaggle GPUs to be used at full scale
(DIRECTIVE.md). The model is Qwen3-14B-AWQ (Apache 2.0, which places no limit on training with its outputs). Screening
and the output format are gen_open.py's, so build_chat.py --open-chat reads the result. Sums are never taken from the
model; the data builds compute them.

    python datasets/boop-2-chat/gen_vllm.py --out /kaggle/working --max-hours 6 --seed 1001

With several GPUs one process is started per GPU, each with its own seed and folder (g0, g1, ...). The model is never
shown evaluation prompts.
"""

import argparse
import json
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the Kaggle runner starts Python with -I
import gen_open as G  # noqa: E402

MODEL = {"repo": "Qwen/Qwen3-14B-AWQ", "revision": "31c69efc29464b6bb0aee1398b5a7b50a99340c3", "licence": "Apache-2.0"}
VLLM = "vllm==0.36.0"


def split(text):
    return [" ".join(t.split()) for t in text.split(";") if t.strip()]


SUBJECTS = split("""
cows; sheep; pigs; hens and eggs; ducks; geese; horses; donkeys; goats; dogs; cats; rabbits; hamsters; guinea pigs;
goldfish; budgies; tortoises; hedgehogs; foxes; badgers; squirrels; deer; mice; rats; bats; owls; robins; blackbirds;
pigeons; swans; seagulls; eagles; penguins; parrots; ostriches; flamingos; woodpeckers; cuckoos; bees; wasps; ants;
butterflies; moths; ladybirds; spiders; worms; snails; slugs; beetles; dragonflies; frogs; toads; newts; snakes;
lizards; crocodiles; turtles; sharks; whales; dolphins; seals; otters; octopuses; crabs; lobsters; jellyfish;
starfish; salmon; lions; tigers; elephants; giraffes; zebras; monkeys; gorillas; bears; pandas; polar bears; wolves;
camels; kangaroos; koalas; dinosaurs; fossils; the Sun; the Moon; the Earth; Mars; Venus; Jupiter; Saturn; Mercury;
stars; comets; meteors; astronauts; rockets; gravity; day and night; the seasons; spring; summer; autumn; winter;
rain; snow; frost; fog; wind; clouds; thunder and lightning; rainbows; tides; rivers; lakes; oceans; islands;
mountains; volcanoes; earthquakes; caves; deserts; rainforests; woodland; grass; trees; oak trees; pine trees; leaves;
roots; seeds; flowers; roses; daffodils; sunflowers; daisies; mushrooms; moss; cacti; apples; pears; bananas; oranges;
lemons; strawberries; grapes; cherries; plums; tomatoes; potatoes; carrots; onions; peas; beans; cabbages; lettuce;
cucumbers; pumpkins; wheat; rice; oats; maize; sugar; salt; honey; milk; butter; cheese; yoghurt; bread; flour; pasta;
chocolate; tea; coffee; cocoa; jam; soup; porridge; pancakes; cakes; biscuits; ice cream; the heart; the lungs; the
brain; the stomach; bones; muscles; skin; blood; teeth; hair and nails; eyes; ears; the nose; the tongue; sleep;
germs; colds; vitamins; water in the body; exercise; electricity; batteries; magnets; light; shadows; mirrors;
colours; sound; echoes; heat; ice; steam; air; oxygen; metals; iron; gold; silver; copper; glass; paper; wood;
plastic; rubber; wool; cotton; silk; leather; stone; sand; clay; coal; wheels; levers; pulleys; gears; clocks;
thermometers; compasses; telescopes; microscopes; cameras; radios; telephones; computers; the internet; fridges;
ovens; washing machines; kettles; light bulbs; bicycles; cars; buses; trains; aeroplanes; helicopters; hot-air
balloons; ships; boats; submarines; lighthouses; bridges; tunnels; canals; roads; windmills; dams; the calendar; days
of the week; months; leap years; hours and minutes; shapes; circles; triangles; squares; odd and even numbers;
measuring length; measuring weight; money; banks; England; Scotland; Wales; Northern Ireland; Ireland; London;
Edinburgh; Cardiff; Belfast; France; Spain; Italy; Germany; Greece; Portugal; the Netherlands; Norway; Sweden; Poland;
Russia; China; Japan; India; Egypt; Kenya; South Africa; Nigeria; Morocco; Canada; the United States; Mexico; Brazil;
Peru; Argentina; Australia; New Zealand; Antarctica; the Arctic; capital cities; flags; languages; famous rivers;
the Thames; the Nile; the Amazon; the Alps; the Himalayas; ancient Egypt; pyramids; the Romans; ancient Greece; the
Vikings; castles; knights; kings and queens; the Stone Age; inventors; the printing press; the steam engine;
libraries; books; fairy tales; poems; painting; drawing; sculpture; music; pianos; guitars; violins; drums; flutes;
singing; dancing; theatre; films; football; cricket; rugby; tennis; swimming; athletics; golf; cycling; chess;
draughts; card games; jigsaws; gardening; knitting; sewing; baking; cooking; camping; fishing; birdwatching; doctors;
nurses; dentists; vets; teachers; farmers; bakers; firefighters; police officers; postal workers; builders;
plumbers; electricians; pilots; sailors; librarians; chefs; hospitals; schools; shops; markets; post offices; farms;
zoos; museums; parks; beaches; recycling; rubbish; saving energy
""")

ASPECTS = split("""
what it is; what it needs or eats; where it comes from or lives; what it looks, sounds or feels like; what people use it
for; how it works or grows; how it differs from something similar; the young, the parts or the names used for it; the
simplest facts a child would ask about it
""")

NAMES = split("""
Ada; Aisha; Alfie; Amara; Amit; Anya; Archie; Arthur; Ava; Beth; Bilal; Bronwen; Callum; Carys; Chen; Chloe; Ciara;
Connor; Daisy; Dafydd; Daniel; Deepa; Dylan; Eilidh; Eleni; Elsie; Emeka; Erin; Ewan; Farah; Finn; Fiona; Freya;
Gareth; George; Grace; Hamza; Hana; Harriet; Harvey; Hazel; Hugo; Ibrahim; Imogen; Iris; Isla; Ivy; Jack; Jamal; Jasmine;
Jonah; Kai; Keira; Kenji; Kofi; Lachlan; Layla; Leon; Lewis; Lily; Lucia; Maeve; Malik; Mabel; Marta; Megan; Mei;
Mohammed; Molly; Nadia; Niamh; Noah; Nora; Olive; Omar; Orla; Oscar; Owen; Poppy; Priya; Rafael; Rhys; Rohan; Rosa;
Rory; Ruby; Sam; Sana; Seren; Siobhan; Sofia; Tariq; Tess; Theo; Tomasz; Una; Vera; Wren; Yusuf; Zara; Zoe
""")
PETS = split("""
Biscuit; Pickle; Mochi; Bramble; Pepper; Waffle; Ziggy; Nutmeg; Clover; Domino; Fudge; Juno; Kipper; Luna; Marble;
Nibbles; Otis; Peanut; Pudding; Rolo; Shadow; Sooty; Toffee; Widget; Basil; Crumpet; Dotty; Figaro; Gizmo; Hector
""")
DETAILS = split("""
their name; their pet's name and what kind of animal it is; their favourite colour; their favourite food; their job;
the town they live in; their hobby; their brother's or sister's name; their best friend's name; the month of their
birthday; the colour of their bike; the thing they are cooking tonight; where they are going on holiday; what they are
learning; their favourite season; the instrument they play
""")
FEELINGS = split("""
happy; excited; proud; grateful; relieved; hopeful; calm; sad; lonely; homesick; angry; annoyed; frustrated;
disappointed; worried; nervous; scared; tired; stressed; overwhelmed; bored; confused; embarrassed; jealous; guilty;
unwell; heartbroken; grieving a pet; grieving a relative
""")
EVENTS = split("""
school or college; work; a job interview; an exam; moving house; a friend; a falling out; a family visit; a new baby;
a pet; a birthday; a holiday; a journey; money; sleep; being ill; a hobby; a competition; a performance; cooking; the
garden; the weather; a lost thing; something broken; a long day; a quiet evening; starting something new; finishing
something hard; being left out; good news; bad news
""")
UNKNOWABLE = split("""
what the person had for breakfast, is wearing, is holding or has in a pocket or a room; the person's age, height, hair
colour, street or phone number, which they never said; what another person the person knows is thinking or did today;
what number or word the person is thinking of; tomorrow's lottery numbers, match results or whether it will rain where
they are; what the person dreamed last night; what time it is for them right now; today's news
""")
CREATIVE = split("""
a very short rhyme of two lines; a tiny story of two or three sentences; a silly name for something; a gentle joke; a
riddle and, when asked, its answer; three words that rhyme; an idea for a rainy afternoon; an idea for a small present
""")
SOCIAL = split("""
saying hello; saying goodbye; good morning; good night; saying thank you; paying Boop a compliment; being a bit rude
to Boop; apologising to Boop; asking how Boop is; asking what Boop can do; asking Boop for help with something vague
""")

# kind -> (weight, shortest acceptable conversation in turns)
KINDS = {"facts": (10, 2), "yes-no": (3, 2), "why-how": (3, 2), "meaning": (2, 2), "follow-up": (3, 4),
         "recall": (4, 4), "correction": (3, 4), "feelings": (6, 2), "unknowable": (3, 2), "clarify": (1, 4),
         "creative": (2, 2), "social": (2, 2), "advice": (2, 2), "negation": (1, 2),
         # added 28 December 2026; weight 0 unless --mix asks for them, so earlier seeds give the same requests
         "relation": (0, 4), "statement-check": (0, 4), "instruction": (0, 2)}


def two(kind):
    if kind[1] >= 4:
        return (' Each conversation has at least two turns from the person and two from Boop, like '
                '{"turns": [["user", "..."], ["assistant", "..."], ["user", "..."], ["assistant", "..."]]}.')
    return ""


def mix_weights(mix):
    """'recall:6,correction:4' -> {kind: weight}; kinds not named are left out. None keeps the defaults."""
    if not mix:
        return {k: w for k, (w, _) in KINDS.items()}
    out = {}
    for part in mix.split(","):
        kind, weight = part.split(":")
        if kind not in KINDS:
            raise SystemExit(f"unknown kind '{kind}'")
        out[kind] = float(weight)
    return out


def request(rng, n=8, weights=None):
    """(kind, topic, prompt)."""
    weights = weights or mix_weights(None)
    kind = rng.choices(list(weights), weights=list(weights.values()))[0]
    subject = rng.choice(SUBJECTS)
    topic = subject
    if kind == "facts":
        body = (f"about {subject}, mostly {rng.choice(ASPECTS)}. Each has one short everyday question and Boop's correct "
                "answer as a full sentence that repeats the main words of the question. Ask about different facts.")
    elif kind == "yes-no":
        body = (f"about {subject}. Each is one yes-or-no question, some with a mistaken idea in it. Boop starts with Yes "
                "or No and then states the correct fact in a few words.")
    elif kind == "why-how":
        body = f"about {subject}. Each asks why or how something is so, and Boop explains it simply and correctly."
    elif kind == "meaning":
        body = (f"each asking what a word to do with {subject} means, or for an opposite or a word with a similar "
                "meaning. Boop gives it clearly, sometimes with a tiny example.")
    elif kind == "follow-up":
        body = f"about {subject}. The person's second question uses 'it' or 'they' and only makes sense after the first answer."
    elif kind == "recall":
        topic = rng.choice(DETAILS)
        body = (f"in which the person first tells Boop {topic}, then talks about {rng.choice(EVENTS)} for a turn, then asks "
                "Boop for that detail. Boop's last reply contains the exact detail and never says it does not know. Use a different detail every time, "
                f"with names such as {', '.join(rng.sample(NAMES, 4))} or pets such as {', '.join(rng.sample(PETS, 3))}.")
    elif kind == "correction":
        topic = rng.choice(DETAILS)
        body = (f"in which the person tells Boop {topic}, then says it was wrong and gives the right one, then asks Boop "
                "what it is now. Boop accepts the change without fuss and answers with the new detail. The person never "
                f"asks about Boop's own life. Use names such as {', '.join(rng.sample(NAMES, 4))} or pets such as "
                f"{', '.join(rng.sample(PETS, 3))}. The shape, with words you must not reuse: "
                '''{"turns": [["user", "My brother is called Quilla."], ["assistant", "Hello to Quilla."], '''
                '''["user", "Sorry, I meant Zebedee."], ["assistant", "Zebedee it is."], '''
                '''["user", "What is my brother called?"], ["assistant", "Your brother is called Zebedee."]]}.''')
    elif kind == "feelings":
        topic = rng.choice(FEELINGS)
        body = (f"in which the person is {topic} because of something to do with {rng.choice(EVENTS)}. Boop's first reply "
                "names the feeling or says how it must be, mentions what happened, and may ask one gentle question. Boop "
                "never invents facts about the person and never just repeats their words.")
    elif kind == "unknowable":
        topic = rng.choice(UNKNOWABLE)
        body = (f"in which the person asks Boop about {topic}. Boop says plainly that it does not know or cannot see it, "
                "never guesses, and may invite the person to tell it.")
    elif kind == "clarify":
        body = ("in which the person's first message is too vague to answer (such as asking about 'it' or 'that thing'), "
                "Boop asks one short question to find out what they mean, the person says, and Boop answers.")
    elif kind == "creative":
        topic = rng.choice(CREATIVE)
        body = f"in which the person asks for {topic} about {subject}, and Boop gives it, short and pleasant."
    elif kind == "social":
        topic = rng.choice(SOCIAL)
        body = f"in which the person is {topic}. Boop answers warmly in one short sentence."
    elif kind == "advice":
        topic = rng.choice(EVENTS)
        body = (f"in which the person asks what to do about a small everyday problem to do with {topic} or a friend or "
                "relative. Boop gives one kind, sensible suggestion.")
    elif kind == "relation":
        topic = rng.choice(EVENTS)
        a, b = rng.sample(NAMES, 2)
        body = (f"in which the person first tells Boop one fact about two people or pets to do with {topic}, such as who "
                "gave, taught, helped or visited whom, who is older or taller, or who has which job; Boop acknowledges it "
                "in a few words; then the person asks which one it was, and Boop names the right one. Ask about either "
                f"side equally often. Use names such as {a}, {b}, {', '.join(rng.sample(NAMES, 3))}, or words such as my "
                "aunt, my brother or my neighbour. The shape, with names you must not reuse: "
                '''{"turns": [["user", "Quilla lent Zebedee a torch."], ["assistant", "That was kind of Quilla."], '''
                '''["user", "Who borrowed the torch?"], ["assistant", "Zebedee borrowed it."]]}.''')
    elif kind == "statement-check":
        topic = rng.choice(DETAILS)
        body = ("in which the person first states one thing about themselves that they can or cannot do, like or do not "
                "like, have or have never done; Boop acknowledges it; the person then talks about something else and "
                "Boop replies; then the person asks a yes-or-no question about the first thing, and Boop answers Yes or "
                "No and restates it. Half the first statements are negative, so half the answers are No. The shape, "
                "with words you must not reuse: "
                '''{"turns": [["user", "I can't juggle."], ["assistant", "Juggling is tricky."], ["user", "It is windy."], '''
                '''["assistant", "Hold on to your hat."], ["user", "Can I juggle?"], ["assistant", "No, you can't juggle."]]}.''')
    elif kind == "instruction":
        body = ("in which the person gives Boop a small exact instruction, such as to say only one given word, to answer "
                "in one word, to answer yes or no, to count up or down between two small numbers, to spell a short word, "
                "to say the opposite of a word, or to name two or three things of a kind. Boop does exactly that and "
                "adds nothing else.")
    else:
        body = (f"about {subject}. Each asks for something that is not so, such as 'name one that is not ...' or 'which "
                "of these does not ...', and Boop answers correctly.")
    casual = " Some people write in lower case, briefly or with a small typo." if rng.random() < 0.4 else ""
    return kind, topic, (f"Write {n} different conversations {body}{two(KINDS[kind])}{casual} "
                         f"{rng.choice(G.VARIETY)}")


_WORDS = re.compile(r"[a-z]{3,}")
_COMMON = set("the and you your are was were for that this with have has had not but its it's did said told name can "
              "what which who how when where does yes about like love one some they them their there here just".split())


def remembered(turns):
    """True when Boop's last reply repeats a detail the person gave earlier (for recall and correction)."""
    said = set(_WORDS.findall(" ".join(t for r, t in turns[:-2] if r == "user").lower())) - _COMMON
    return bool(said & set(_WORDS.findall(turns[-1][1].lower())))


_ASKS = re.compile(r"\?|^\s*(what|who|where|which|when|how|remind|tell|say|can you|do you|and )", re.I)
_NO_ANSWER = re.compile(r"(don't|do not) know|not sure|no idea|can't (tell|know|see|remember)|haven't (told|said)", re.I)
_CHANGES = re.compile(r"\b(sorry|actually|no|not|wrong|meant|mean|changed|instead|oops|wait|correction|really)\b", re.I)
_NEGATION = re.compile(r"\b(not|never|no|cannot|without)\b|n't\b", re.I)


_ABOUT_BOOP = re.compile(r"\byour (favourite|name)\b", re.I)


def _details(*texts):
    return set(_WORDS.findall(" ".join(texts).lower())) - _COMMON


def sound(kind, turns):
    """Whether a conversation of a memory kind has the shape it was asked for. Used by targeted runs only."""
    if any(n in t for _, t in turns for n in ("Quilla", "Zebedee", "juggl")):  # the prompts' examples
        return False
    if kind not in ("recall", "correction", "relation", "statement-check"):
        return True
    users = [t for r, t in turns if r == "user"]
    question, answer = users[-1], turns[-1][1]
    if len(users) < 2 or "?" in users[0] or not _ASKS.search(question) or _NO_ANSWER.search(answer):
        return False
    if kind != "statement-check":
        if _ABOUT_BOOP.search(question):
            return False
        if kind == "correction":  # the answer gives a word that arrived with the correction
            given = _details(*[u for u in users[1:-1] if _CHANGES.search(u)]) - _details(users[0])
        else:  # the answer gives an earlier word that the question did not
            given = _details(*users[:-1]) - _details(question)
        return bool(given & _details(answer))
    if kind == "statement-check":
        yes_no = re.match(r"\W*(yes|no)\b", answer, re.I)
        said = set(_WORDS.findall(users[0].lower())) - _COMMON
        if len(users) < 3 or not yes_no or not said & set(_WORDS.findall(answer.lower())):
            return False
        return bool(_NEGATION.search(question)) or (yes_no[1].lower() == "no") == bool(_NEGATION.search(users[0]))
    return True


class Keeper(G.Keeper):
    """gen_open's screen and de-duplication; a fact may be met a few more times, asked in different words."""

    def take(self, line, min_turns=2, max_reply=2, recall=False, kind=None):
        turns, why = G.clean(line)
        if turns and kind and not sound(kind, turns):
            turns, why = None, "wrong-shape"
        if turns and len(turns) < min_turns:
            turns, why = None, "too-few-turns"
        if turns and recall and not remembered(turns):
            turns, why = None, "forgot"
        if not turns:
            self.stats[why] += 1
            return None
        k = G.key(turns[0][1] + " | " + turns[1][1])
        long = [G.key(t) for r, t in turns if r == "assistant" and len(t.split()) >= 6]
        if k in self.seen or any(self.replies[h] >= max_reply for h in long):
            self.stats["duplicate"] += 1
            return None
        self.seen.add(k)
        self.replies.update(long)
        self.stats["kept"] += 1
        return turns


def worker(a):
    from vllm import LLM, SamplingParams
    t0 = time.time()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    llm = LLM(model=a.model, revision=a.revision, dtype="float16", max_model_len=2048, gpu_memory_utilization=a.memory,
              max_num_seqs=a.parallel, seed=a.seed)
    print(f"model ready after {time.time() - t0:.0f} s", flush=True)
    rng, keeper, tokens, batches = random.Random(a.seed), Keeper(), 0, 0
    weights = mix_weights(a.mix)
    start = time.time()

    def stats():
        return {"batches": batches, "completion_tokens": tokens, "tokens_per_s": round(tokens / max(1.0, time.time() - start), 1),
                "stats": dict(keeper.stats), "seed": a.seed, "model": {**MODEL, "repo": a.model}, "elapsed_s": round(time.time() - t0)}

    # a targeted mix goes to its own file, so the data build can weight it apart from the ordinary conversations
    with open(out / ("targeted.jsonl" if a.mix else "open.jsonl"), "a", encoding="utf-8") as f:
        while keeper.stats["kept"] < a.target and time.time() - t0 < a.max_hours * 3600:
            reqs = [request(rng, weights=weights) for _ in range(a.batch)]
            msgs = [[{"role": "system", "content": G.SYSTEM}, {"role": "user", "content": u}] for _, _, u in reqs]
            sp = SamplingParams(temperature=0.85, top_p=0.95, max_tokens=800, seed=a.seed * 1_000_003 + batches)
            res = llm.chat(msgs, sp, chat_template_kwargs={"enable_thinking": False}, use_tqdm=False)
            batches += 1
            for (kind, topic, _), r in zip(reqs, res):
                o = r.outputs[0]
                tokens += len(o.token_ids)
                for line in G.conversations(o.text):
                    turns = keeper.take(line, KINDS[kind][1],
                                        4 if kind in ("facts", "yes-no", "unknowable", "instruction") else 2,
                                        kind in ("recall", "correction", "relation"), kind if a.mix else None)
                    if turns:
                        f.write(json.dumps({"turns": turns, "kind": kind, "topic": topic}, ensure_ascii=False) + "\n")
            f.flush()
            st = stats()
            (out / "open-stats.json").write_text(json.dumps(st, indent=1))
            print(json.dumps({k: st[k] for k in ("batches", "tokens_per_s", "stats", "elapsed_s")}), flush=True)
    st = stats()
    (out / "open-stats.json").write_text(json.dumps(st, indent=1))
    print("done", json.dumps(st["stats"]), flush=True)


def environment(venv="/tmp/vllm-venv"):
    """A Python that can import vLLM. Where the machine lacks it, it goes in its own environment so that the
    machine's other packages cannot clash with it."""
    try:
        import vllm  # noqa: F401
        return sys.executable
    except ImportError:
        pass
    python = venv + "/bin/python"
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "uv"], check=True)
    subprocess.run([sys.executable, "-m", "uv", "venv", "-q", venv], check=True)
    subprocess.run([sys.executable, "-m", "uv", "pip", "install", "-q", "--python", python, VLLM], check=True)
    return python


def gpus():
    r = subprocess.run(["nvidia-smi", "--query-gpu=index", "--format=csv,noheader"], capture_output=True, text=True)
    return [x.strip() for x in r.stdout.split()] if r.returncode == 0 else []


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=1001)
    ap.add_argument("--max-hours", type=float, default=6.0)
    ap.add_argument("--target", type=int, default=600000, help="stop after this many kept conversations per GPU")
    ap.add_argument("--batch", type=int, default=384, help="requests handed to vLLM at a time")
    ap.add_argument("--parallel", type=int, default=128, help="sequences decoded at once")
    ap.add_argument("--memory", type=float, default=0.92)
    ap.add_argument("--model", default=MODEL["repo"])
    ap.add_argument("--revision", default=MODEL["revision"])
    ap.add_argument("--mix", help="kind:weight pairs, such as recall:4,correction:3; default: every usual kind")
    ap.add_argument("--worker", action="store_true", help="run in this process on the visible GPU")
    a = ap.parse_args(argv)
    if a.worker:
        return worker(a)
    python = environment()
    ids = gpus()
    if not ids:
        raise SystemExit("no GPU")
    procs = []
    for i, g in enumerate(ids):
        args = [python, str(Path(__file__).resolve()), "--worker", "--out", str(Path(a.out) / f"g{g}"),
                "--seed", str(a.seed + i), "--max-hours", str(a.max_hours), "--target", str(a.target),
                "--batch", str(a.batch), "--parallel", str(a.parallel), "--memory", str(a.memory),
                "--model", a.model, "--revision", a.revision] + (["--mix", a.mix] if a.mix else [])
        Path(a.out, f"g{g}").mkdir(parents=True, exist_ok=True)
        log = open(Path(a.out, f"g{g}", "worker.log"), "w")
        procs.append((g, subprocess.Popen(args, env=dict(os.environ, CUDA_VISIBLE_DEVICES=g), stdout=log,
                                          stderr=subprocess.STDOUT)))
        time.sleep(120 if i + 1 < len(ids) else 0)  # one download and one compile at a time
    t0 = time.time()
    while any(p.poll() is None for _, p in procs):
        time.sleep(600 if time.time() - t0 > 900 else 60)
        for g, _ in procs:
            s = Path(a.out, f"g{g}", "open-stats.json")
            if s.exists():
                d = json.loads(s.read_text())
                print(f"gpu {g}", json.dumps({k: d[k] for k in ("tokens_per_s", "stats", "elapsed_s")}), flush=True)
    bad = [(g, p.returncode) for g, p in procs if p.returncode]
    for g, _ in bad:
        print(Path(a.out, f"g{g}", "worker.log").read_text()[-3000:], flush=True)
    if len(bad) == len(procs):
        raise SystemExit(f"every worker failed: {bad}")


if __name__ == "__main__":
    main()
