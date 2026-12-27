"""Boop 2 evaluation on Boop's training hardware (rules: RULES.md): Kaggle GPU T4 x2 under torchrun, or
TPU v5e-8 under torch_xla. Work is split across the devices; each takes a disjoint share of the
conversations; rank 0 merges and writes.

    torchrun --standalone --nproc_per_node 2 evaluations/boop-2/eval2.py --backend gpu --mode dev --data D --out /kaggle/working
    python evaluations/boop-2/eval2.py --backend tpu --mode quant --data D --weights W --out /kaggle/working
    ... --mode test --data D --weights W --baselines B --out /kaggle/working

dev    DEV probes (greedy + 3 sampled), dialogue dev loss and held-out dev bits per byte for every
       candidate weights file; picks the candidate by the fixed rule.
quant  float32 vs int8 vs int4 (as the browser computes them) on DEV data, plus browser parity
       fixtures (tokens, logits, greedy continuation) from the exported arithmetic.
test   the frozen candidate and Boop-1.7 on the Boop 2 TEST probes and the historical Boop-1.7 TEST
       probes, held-out test bits per byte on identical text, memorisation and private-data checks.

Generation uses fixed shapes (a right-padded [64, 512] buffer per chip; logits read at each row's
last real position), so XLA compiles one graph per model and never per length, and CUDA reuses its
kernels.
"""

import argparse
import glob
import hashlib
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

TEMPERATURE, TOP_K, MAX_CHARS, SAMPLES = 0.7, 15, 300, 3
BUF, BATCH, MAX_NEW = 512, 64, 120
TRIM_PAD = False
T0 = time.time()


def seed_for(number, k):
    return 20260000 + 10 * number + k


# ------------------------------------------------------------------------------- model adapters
class Boop2Adapter:
    """Boop 2 with its chat template and system turn."""

    name = "boop-2"
    system = None

    def __init__(self, x, state, tok, system=None):
        import torch
        from boop import model2
        self.torch, self.x, self.tok = torch, x, tok
        self.system = system  # None: the tokeniser's default (v1)
        self.m = model2.Boop2()
        self.m.load_state_dict(state)
        self.m.to(x.device).eval()
        self.stop = {5, 1}  # <|end|>, <|endoftext|>

    def prompt(self, history, user):
        turns = []
        for u, b in history:
            turns += [("user", u), ("assistant", b)]
        turns.append(("user", user))
        return (self.tok.chat(turns) if self.system is None else self.tok.chat(turns, system=self.system))[0]

    def last_logits(self, ids, lens):
        t = self.torch
        B, T = ids.shape
        seg = (np.arange(T)[None, :] < lens[:, None]).astype(np.int32)
        pos = np.broadcast_to(np.arange(T, dtype=np.int32), (B, T)).copy()
        d = self.x.device
        ac = t.autocast("cuda", dtype=t.float16) if d.type == "cuda" else t.autocast("xla", dtype=t.bfloat16)
        with t.no_grad(), ac:
            h, _ = self.m.hidden(t.from_numpy(ids).long().to(d), t.from_numpy(pos).to(d), t.from_numpy(seg).to(d))
            hl = h[t.arange(B, device=d), t.from_numpy(lens - 1).long().to(d)]
            lg = self.m.logits(hl).float()
        return lg.cpu().numpy()

    def decode(self, ids):
        return self.tok.decode(ids)

    def piece_chars(self, i):
        return len(self.tok.decode([i]))


class Boop17Adapter:
    """Boop-1.7 in its own User:/Boop: format, character-limited, stopping at a newline."""

    name = "boop-1.7"

    def __init__(self, x, weights, tokeniser):
        import torch
        from boop.inference import load_boop
        self.torch, self.x = torch, x
        self.m, self.tok = load_boop(weights=weights, tokeniser=tokeniser)
        self.m.to(x.device).eval()
        self.stop = {self.tok.stoi["\n"]}
        self.block = self.m.cfg.block_size

    def prompt(self, history, user):
        from boop.inference import chat_prompt
        return self.tok.encode(chat_prompt(history, user))[-self.block:]

    def last_logits(self, ids, lens):
        t = self.torch
        B = ids.shape[0]
        d = self.x.device
        with t.no_grad():
            lg, _ = self.m(t.from_numpy(ids[:, :self.block]).long().to(d))
            out = lg[t.arange(B, device=d), t.from_numpy(lens - 1).long().to(d)].float()
        return out.cpu().numpy()

    def decode(self, ids):
        return self.tok.decode(ids)

    def piece_chars(self, i):
        return len(self.tok.chars[i])


# ------------------------------------------------------------------------------------ generation
def adjust(row, gen, dec):
    """Decoding rules applied to one row of logits before the sampler (all optional):
    rep_penalty r divides positive logits (multiplies negative ones) of tokens already in this reply;
    no_repeat_ngram n forbids any token that would repeat an n-token sequence of this reply.
    Only the reply so far counts, so copying names and numbers from the conversation is unaffected."""
    if not dec or not gen:
        return row
    row = row.copy()
    r = dec.get("rep_penalty")
    if r and r != 1.0:
        ids = np.fromiter(set(gen) - dec.get("_exempt", frozenset()), dtype=np.int64)
        v = row[ids]
        row[ids] = np.where(v > 0, v / r, v * r)
    n = dec.get("no_repeat_ngram")
    if n and len(gen) >= n:
        pre = tuple(gen[-(n - 1):])
        for i in range(len(gen) - n + 1):
            if tuple(gen[i:i + n - 1]) == pre:
                row[gen[i + n - 1]] = -np.inf
    return row


FUNCTION_WORDS = frozenset("""a an the and or but so of to in on at for with from by as is are was were be been am
i you he she it we they me him her us them my your his its our their this that these those not no do does did have has
had will would can could should if then than there here what which who how when where why""".split())


def exempt_ids(adapter):
    """Token ids that a 'rep_exempt' decoding leaves unpenalised: pieces that are only whitespace or
    punctuation, and common English function words (with or without a leading space).  Ordinary
    language reuses these constantly; penalising them is what makes penalised replies stilted."""
    tok = getattr(adapter, "tok", None)
    if tok is None:
        return frozenset()
    out = set()
    for i in range(tok.tok.get_vocab_size()):
        t = adapter.decode([i])
        w = t.strip().lower()
        if t and (not w or not any(ch.isalnum() for ch in w) or w in FUNCTION_WORDS):
            out.add(i)
    return frozenset(out)


def reply_nll(adapter, prompts, replies, batch=8):
    """Mean negative log-likelihood (nats per token, reply tokens plus <|end|>) of each reply under
    the adapter's own unmodified distribution.  Comparing a penalised decoding's replies with the
    baseline's shows how far the penalty pushes text away from what the model finds natural."""
    t = adapter.torch
    d = adapter.x.device
    seqs = []
    for p, r in zip(prompts, replies):
        rid = adapter.tok.encode(r) + [5]
        p = p[-(BUF - len(rid)):] if len(rid) < BUF else p[-1:]
        seqs.append((p, rid[:BUF - len(p)]))
    out = []
    for s in range(0, len(seqs), batch):
        ch = seqs[s:s + batch]
        T = max(len(p) + len(r) for p, r in ch)
        ids = np.zeros((len(ch), T), np.int64)
        seg = np.zeros((len(ch), T), np.int32)
        for k, (p, r) in enumerate(ch):
            ids[k, :len(p) + len(r)] = p + r
            seg[k, :len(p) + len(r)] = 1
        pos = np.broadcast_to(np.arange(T, dtype=np.int32), ids.shape).copy()
        ac = t.autocast("cuda", dtype=t.float16) if d.type == "cuda" else t.autocast("xla", dtype=t.bfloat16)
        with t.no_grad(), ac:
            h, _ = adapter.m.hidden(t.from_numpy(ids).to(d), t.from_numpy(pos).to(d), t.from_numpy(seg).to(d))
            lp = t.log_softmax(adapter.m.logits(h).float(), -1)
        for k, (p, r) in enumerate(ch):
            a = len(p)
            tgt = t.tensor(r, device=d)
            out.append(float(-lp[k, a - 1:a - 1 + len(r)].gather(-1, tgt[:, None]).mean()))
    return out


def generate(adapter, jobs, dec=None):
    """jobs: list of dicts {prompt ids, seed or None for greedy}. Returns reply strings.

    Same algorithm as src/boop/reference.py's sampler (mulberry32, top-k, temperature), so seeded
    replies are reproducible; greedy picks the arg-max."""
    from boop.reference import Mulberry32, sample
    if dec and dec.get("rep_exempt") and "_exempt" not in dec:
        dec = dict(dec, _exempt=exempt_ids(adapter))
    limit = min(BUF, getattr(adapter, "block", BUF))
    out = [None] * len(jobs)
    for s in range(0, len(jobs), BATCH):
        chunk = jobs[s:s + BATCH]
        ids = np.zeros((BATCH, BUF), np.int64)
        lens = np.ones(BATCH, np.int64)
        gen = [[] for _ in chunk]
        rng = [Mulberry32(j["seed"]) if j["seed"] is not None else None for j in chunk]
        alive = []
        for r, j in enumerate(chunk):
            p = j["prompt"][-(limit - MAX_NEW):]
            ids[r, :len(p)] = p
            lens[r] = len(p)
            alive.append(r)
        chars = [0] * len(chunk)
        while alive:
            # TRIM_PAD (opt-in, --trim-pad) drops right-hand padding columns no row has reached yet.
            # Causal masking makes this mathematically identical; half-precision kernels may still
            # round differently, so compare only decodings run under the same setting.
            w = min(BUF, -(-int(lens.max()) // 64) * 64) if TRIM_PAD else BUF
            lg = adapter.last_logits(np.ascontiguousarray(ids[:, :w]), lens)
            still = []
            for r in alive:
                row = adjust(lg[r], gen[r], dec)
                temp = (dec or {}).get("temperature", TEMPERATURE)
                topk = (dec or {}).get("top_k", TOP_K)
                nxt = int(np.argmax(row)) if rng[r] is None else sample(row.tolist(), temp, topk, rng[r])
                if nxt in adapter.stop:
                    continue
                gen[r].append(nxt)
                chars[r] += adapter.piece_chars(nxt)
                if lens[r] >= limit or chars[r] >= MAX_CHARS or len(gen[r]) >= MAX_NEW:
                    continue
                ids[r, lens[r]] = nxt
                lens[r] += 1
                still.append(r)
            alive = still
        for r in range(len(chunk)):
            out[s + r] = adapter.decode(gen[r])[:MAX_CHARS].strip()
    return out


def run_probes(x, adapter, probes, dec=None):
    """Every rank takes a disjoint share of (probe, sample) jobs; returns merged rows on rank 0."""
    from training.common.loop import collect, write_rank
    import score
    jobs = []
    for p in probes:
        pr = adapter.prompt([tuple(h) for h in p["history"]], p["user"])
        jobs.append({"probe": p["id"], "k": -1, "prompt": pr, "seed": None})
        for k in range(SAMPLES):
            jobs.append({"probe": p["id"], "k": k, "prompt": pr, "seed": seed_for(p["number"], k)})
    mine = jobs[x.rank::x.world]
    replies = generate(adapter, mine, dec)
    dtag = hashlib.sha1(json.dumps(dec, sort_keys=True).encode()).hexdigest()[:6]
    tag = f"gen-{adapter.name}-{len(probes)}-{hashlib.sha1(probes[0]['id'].encode()).hexdigest()[:6]}-{dtag}"
    write_rank(tag, x.rank, [{"probe": j["probe"], "k": j["k"], "reply": r} for j, r in zip(mine, replies)])
    allr = collect(x, tag)
    if x.rank != 0:
        return None
    got = {}
    for part in allr:
        for g in part:
            got[(g["probe"], g["k"])] = g["reply"]
    rows = []
    for p in probes:
        greedy = got[(p["id"], -1)]
        sampled = [got[(p["id"], k)] for k in range(SAMPLES)]
        rows.append({"id": p["id"], "category": p["category"], "user": p["user"], "greedy_reply": greedy,
                     "sampled_replies": sampled, "greedy": score.passes(greedy, p)[0],
                     "sampled": [score.passes(r, p)[0] for r in sampled],
                     "why_greedy": score.passes(greedy, p)[1]})
    return rows


def probe_sets():
    import probes as P
    dev = [dict(p, id=f"b2-dev-{i:03d}", number=i) for i, p in enumerate(P.DEV)]
    test = [dict(p, id=f"b2-test-{i:03d}", number=1000 + i) for i, p in enumerate(P.TEST)]
    return dev, test


def v2_sets():
    import probes_v2 as P2
    dev2 = [dict(p, id=f"b2-dev2-{i:03d}", number=4000 + i) for i, p in enumerate(P2.DEV2)]
    final = [dict(p, id=f"b2-final-{i:03d}", number=6000 + i) for i, p in enumerate(P2.FINAL)]
    return dev2, final


def extra_set():
    import probes_extra as PX
    return [dict(p, id=f"b2-extra-{i:03d}", number=3000 + i) for i, p in enumerate(PX.EXTRA)]


def historical(baselines):
    sys.path.insert(0, str(ROOT / "evaluations/boop-1.7"))
    import handwritten as hw
    out = [dict(p, source="handwritten") for p in hw.TEST]
    f = Path(baselines) / "test_probes.jsonl"
    out += [dict(json.loads(l), source="generated") for l in open(f, encoding="utf-8")]
    for i, p in enumerate(out):
        p.setdefault("re", [])
        p.setdefault("nre", [])
        p["id"] = f"h17-test-{i:03d}"
        p["number"] = 5000 + i
    return out


def summarise(rows):
    import score
    ms, cats = score.macro(rows, "sampled")
    mg, catg = score.macro(rows, "greedy")
    allrep = [r for row in rows for r in row["sampled_replies"]]
    pers = re.compile(r"\bboop!|\bhehe|\*[a-z][a-z ]+\*|\byay\b|\baww", re.I)
    return {"macro_sampled": round(ms, 4), "macro_greedy": round(mg, 4),
            "micro_sampled": round(sum(sum(r["sampled"]) for r in rows) / (SAMPLES * len(rows)), 4),
            "categories_sampled": {k: round(v, 3) for k, v in sorted(cats.items())},
            "categories_greedy": {k: round(v, 3) for k, v in sorted(catg.items())},
            "repeated_sentence_rate": round(score.repeated_sentence_rate(allrep), 3),
            "self_repetition_rate": round(score.self_repetition_rate(allrep), 3),
            "empty_reply_rate": round(sum(not r.strip() for r in allrep) / max(1, len(allrep)), 3),
            "playful_marker_rate": round(sum(bool(pers.search(r)) for r in allrep) / max(1, len(allrep)), 3),
            "mean_reply_words": round(sum(len(r.split()) for r in allrep) / max(1, len(allrep)), 1),
            "distinct_2": round(_distinct2(allrep), 3)}


def _distinct2(replies):
    """Mean share of distinct word bigrams within each reply (1.0 = no bigram repeated)."""
    vals = []
    for r in replies:
        w = r.lower().split()
        bg = list(zip(w, w[1:]))
        if bg:
            vals.append(len(set(bg)) / len(bg))
    return sum(vals) / max(1, len(vals))


# ---------------------------------------------------------------------------------- likelihoods
def heldout_bpb(x, adapter_or_eng, args, split, eng=None):
    from training.common import data as data2
    import torch
    man = data2.load_manifest(args.data)
    tb = torch.tensor(man["token_bytes"], dtype=torch.float32, device=x.device)
    res = {}
    names = sorted(k for k in man["packed"] if k.startswith(f"heldout.{split}.")) + [f"sft.{split}"]
    for name in names:
        arr = data2.Arrays(args.data, name)
        n = min(arr.rows, 64 if name.startswith("heldout") else 512)
        per = -(-n // x.world)
        idx = list(range(x.rank * per, min(n, (x.rank + 1) * per)))
        nats = torch.zeros((), device=x.device)
        byts = torch.zeros((), device=x.device)
        cnt = torch.zeros((), device=x.device)
        for i in range(0, per, 4):
            sel = idx[i:i + 4]
            real = len(sel)
            sel = (sel + [0] * 4)[:4]
            tok, seg, msk = data2.gather({name: arr}, [(name, j) for j in sel])
            b = data2.make_batch(tok, seg, msk, 1.0)
            b["w"][real:] = 0
            d = eng.to_dev(b)
            with torch.no_grad():
                _, raw, _ = eng.forward_loss(d)
            w = d["w"].reshape(-1)
            nats = nats + raw
            byts = byts + (tb[d["tgt"].reshape(-1)] * (w > 0)).sum()
            cnt = cnt + (w > 0).sum()
        nats, byts, cnt = (x.all_reduce_sum(t) for t in (nats, byts, cnt))
        x.sync()
        res[name] = {"loss": round(nats.item() / max(cnt.item(), 1), 5), "targets": int(cnt.item())}
        if name.startswith("heldout"):
            res[name]["bits_per_byte"] = round(nats.item() / math.log(2) / max(byts.item(), 1), 5)
    return res


def content_hash(state):
    h = hashlib.sha256()
    for k in sorted(state):
        h.update(k.encode())
        h.update(state[k].detach().cpu().contiguous().float().numpy().tobytes())
    return h.hexdigest()


def one_file(pattern):
    """The path itself, or the single file a glob pattern matches."""
    if "*" not in pattern:
        return pattern
    hits = sorted(glob.glob(pattern, recursive=True))
    if len(hits) != 1:
        raise SystemExit(f"expected exactly one file for {pattern}, found {hits}")
    return hits[0]


def load_state(path):
    import torch
    st = torch.load(path, map_location="cpu", weights_only=False)
    return st["model"] if "model" in st and isinstance(st["model"], dict) else st


def engine_with(x, state, plan):
    eng = x.make_engine(plan)
    eng.model.load_state_dict({k: v.to(x.device) for k, v in state.items()})
    eng.model.eval()
    return eng


# --------------------------------------------------------------------------------------- modes
def mode_dev(x, args, report):
    from boop import bpe2
    plan = args.plan
    tok = bpe2.Bpe2(str(Path(args.data) / "tokenizer.json"))
    dev, _ = probe_sets()
    files = sorted({f for g in args.weights_glob.split(",") for f in glob.glob(g, recursive=True)})
    report["candidates"] = []
    report["duplicates"] = {}
    seen = {}
    for f in files:
        st = load_state(f)
        ch = content_hash(st)
        if ch in seen:
            report["duplicates"][f] = seen[ch]
            continue
        seen[ch] = f
        eng = engine_with(x, st, plan)
        lik = heldout_bpb(x, None, args, "dev", eng=eng)
        ad = Boop2Adapter(x, st, tok, system=bpe2.SYSTEM_PROMPTS[args.system_prompt])
        rows = run_probes(x, ad, dev)
        if x.rank == 0:
            s = summarise(rows)
            side = Path(f).with_suffix(".json")
            c = {"file": f, "sha256": hashlib.sha256(Path(f).read_bytes()).hexdigest(), "tensor_sha256": ch,
                 "meta": json.loads(side.read_text()) if side.exists() else None, "likelihood": lik, "dev": s,
                 "rows": rows}
            report["candidates"].append(c)
            print(f"[{time.time() - T0:6.0f}s] {Path(f).name} dev macro {s['macro_sampled']} greedy {s['macro_greedy']} "
                  f"sft.dev loss {lik['sft.dev']['loss']}", flush=True)
        del eng, ad
    if x.rank == 0 and report["candidates"]:
        cs = report["candidates"]
        top = max(c["dev"]["macro_sampled"] for c in cs)
        near = [c for c in cs if top - c["dev"]["macro_sampled"] <= 0.01]
        best = min(near, key=lambda c: c["likelihood"]["sft.dev"]["loss"])
        report["selected"] = {"file": best["file"], "sha256": best["sha256"],
                              "rule": "highest DEV macro sampled pass rate; within 1 point, lowest dialogue dev loss"}


def distortion(adapter, rows, probes, summary, key="reply_nll"):
    """Adds each sampled reply's NLL under the adapter's unmodified model to its rows (as `key`) and means
    to the summary. With the candidate itself: how far decoding pushes replies from the model's own
    distribution. With one fixed reference model: a naturalness measure comparable across candidates."""
    pm = {p["id"]: adapter.prompt([tuple(h) for h in p["history"]], p["user"]) for p in probes}
    P, R, where = [], [], []
    for i, row in enumerate(rows):
        for k, rep in enumerate(row["sampled_replies"]):
            if rep.strip():
                P.append(pm[row["id"]])
                R.append(rep)
                where.append((i, k))
    nll = reply_nll(adapter, P, R) if P else []
    for (i, k), v in zip(where, nll):
        rows[i].setdefault(key, [None] * len(rows[i]["sampled_replies"]))[k] = round(v, 4)
    by = {}
    for (i, _), v in zip(where, nll):
        by.setdefault(rows[i]["category"], []).append(v)
    summary[f"{key}_mean"] = round(sum(nll) / max(1, len(nll)), 4)
    summary[f"{key}_by_category"] = {c: round(sum(v) / len(v), 4) for c, v in sorted(by.items())}


def mode_dev2(x, args, report):
    """Round two development: every candidate (deduplicated) under every decoding on DEV and DEV2.
    dev_score = mean of the DEV and DEV2 macro sampled pass rates (RULES.md, round two)."""
    from boop import bpe2
    tok = bpe2.Bpe2(str(Path(args.data) / "tokenizer.json"))
    dev, _ = probe_sets()
    dev2, _ = v2_sets()
    decs = json.loads(args.decodings) if args.decodings else [{"name": "baseline"}]
    files = [f for g in args.weights_glob.split(",") if g for f in sorted(glob.glob(g, recursive=True))]
    report.setdefault("candidates", [])
    report["system_prompt"] = args.system_prompt
    seen = {}
    ref = None
    if getattr(args, "reference_weights", None):  # one fixed model scores every candidate's replies (comparable naturalness)
        ref = Boop2Adapter(x, load_state(args.reference_weights), tok)
        report["reference_weights"] = args.reference_weights
    for f in files:
        st = load_state(f)
        ch = content_hash(st)
        if ch in seen:
            report.setdefault("duplicates", {})[f] = seen[ch]
            continue
        seen[ch] = f
        eng = engine_with(x, st, args.plan)
        lik = heldout_bpb(x, None, args, "dev", eng=eng)
        del eng
        ad = Boop2Adapter(x, st, tok, system=bpe2.SYSTEM_PROMPTS[args.system_prompt])
        for dec in decs:
            d = {k: v for k, v in dec.items() if k != "name"}
            r1 = run_probes(x, ad, dev, d)
            r2 = run_probes(x, ad, dev2, d)
            if x.rank == 0:
                s1, s2 = summarise(r1), summarise(r2)
                if getattr(args, "distortion", False):
                    for rows, probes, sm in ((r1, dev, s1), (r2, dev2, s2)):
                        distortion(ad, rows, probes, sm)
                if ref is not None:
                    for rows, probes, sm in ((r1, dev, s1), (r2, dev2, s2)):
                        distortion(ref, rows, probes, sm, key="reference_nll")
                score_ = round((s1["macro_sampled"] + s2["macro_sampled"]) / 2, 4)
                side = Path(f).with_suffix(".json")
                report["candidates"].append({"file": f, "tensor_sha256": ch, "decoding": dec, "dev_score": score_,
                                             "meta": json.loads(side.read_text()) if side.exists() else None,
                                             "likelihood": lik, "dev": s1, "dev2": s2, "rows_dev": r1, "rows_dev2": r2})
                print(f"[{time.time() - T0:6.0f}s] {f.split('/')[-3:]} {dec['name']} score {score_} dev {s1['macro_sampled']} "
                      f"dev2 {s2['macro_sampled']} rep {s2['self_repetition_rate']} cats {s2['categories_sampled']} "
                      f"sft.dev {lik['sft.dev']['loss']}", flush=True)
        del ad
    if args.baselines:  # Boop-1.7 under the same probes and sampler, in its own format; never a candidate
        b17 = Boop17Adapter(x, str(Path(args.baselines) / "boop-1.7.pt"), str(Path(args.baselines) / "tokenizer.json"))
        r1, r2 = run_probes(x, b17, dev), run_probes(x, b17, dev2)
        if x.rank == 0:
            s1, s2 = summarise(r1), summarise(r2)
            if ref is not None:
                for rows, probes, sm in ((r1, dev, s1), (r2, dev2, s2)):
                    distortion(ref, rows, probes, sm, key="reference_nll")
            report["baseline_boop17"] = {"decoding": {"name": "boop-1.7 own format"},
                                         "dev_score": round((s1["macro_sampled"] + s2["macro_sampled"]) / 2, 4),
                                         "dev": s1, "dev2": s2, "rows_dev": r1, "rows_dev2": r2}
            print(f"[{time.time() - T0:6.0f}s] boop-1.7 score {report['baseline_boop17']['dev_score']} dev {s1['macro_sampled']} "
                  f"dev2 {s2['macro_sampled']} cats {s2['categories_sampled']}", flush=True)
        del b17
    if x.rank == 0 and report["candidates"]:
        best = max(report["candidates"], key=lambda c: c["dev_score"])
        report["selected"] = {"file": best["file"], "decoding": best["decoding"], "dev_score": best["dev_score"],
                              "rule": "highest mean of DEV and DEV2 macro sampled pass rates (round two)"}


def mode_quant(x, args, report):
    from boop import bpe2, quant2
    plan = args.plan
    tok = bpe2.Bpe2(str(Path(args.data) / "tokenizer.json"))
    dev, _ = probe_sets()
    base = load_state(args.weights)
    res = {}
    fmts = ["f32"] + [f for f in args.formats.split(",") if f != "f32"]
    dec = json.loads(args.decodings)[0] if args.decodings else None
    report["quant_decoding"] = dec
    for fmt in fmts:
        st = quant2.quantised_state(base, fmt)
        eng = engine_with(x, st, plan)
        lik = heldout_bpb(x, None, args, "dev", eng=eng)
        rows = run_probes(x, Boop2Adapter(x, st, tok), dev, dec)
        if x.rank == 0:
            res[fmt] = {"likelihood": lik, "dev": summarise(rows), "greedy": [r["greedy_reply"] for r in rows]}
            print(f"[{time.time() - T0:6.0f}s] {fmt}", res[fmt]["dev"]["macro_sampled"], flush=True)
        if fmt == "int4":
            parity_fixture(x, args, st, tok, report)
        del eng
    if x.rank == 0:
        ref = res["f32"]
        for fmt in fmts[1:]:
            r = res[fmt]
            names = [k for k in ref["likelihood"] if k.startswith("heldout")]
            bpb_ref = sum(ref["likelihood"][k]["bits_per_byte"] for k in names) / len(names)
            bpb = sum(r["likelihood"][k]["bits_per_byte"] for k in names) / len(names)
            agree = sum(a == b for a, b in zip(ref["greedy"], r["greedy"])) / len(ref["greedy"])
            r["vs_f32"] = {"bpb_relative_increase": round(bpb / bpb_ref - 1, 5), "identical_greedy": round(agree, 3),
                           "macro_sampled_change_points": round(100 * (r["dev"]["macro_sampled"] - ref["dev"]["macro_sampled"]), 2)}
        lim = {"int8": (0.01, 0.90, -3), "mixed8": (0.01, 0.90, -3), "int4": (0.03, 0.75, -5)}
        ok = {f: res[f]["vs_f32"]["bpb_relative_increase"] <= lim[f][0] and res[f]["vs_f32"]["identical_greedy"] >= lim[f][1]
              and res[f]["vs_f32"]["macro_sampled_change_points"] >= lim[f][2] for f in fmts[1:]}
        report["formats"] = res
        report["acceptable"] = ok
        report["browser_exports"] = browser_exports(args, fmts)
        report["chosen_format"] = next((f for f in ("int4", "int8", "mixed8") if ok.get(f)), "f32")


def browser_exports(args, fmts=("f32", "int8", "int4")):
    """Export the selected weights in each browser encoding; report exact download sizes and the
    memory the format-4 engine allocates (weights kept encoded, float32 key/value cache for the full
    context). Memory is calculated from the engine's allocations, not measured in a browser."""
    from boop import export2
    from boop.model2 import Config
    c = Config()
    kv = 2 * c.layers * c.context * c.width * 4
    out = {}
    for fmt in fmts:
        d = Path(args.out) / f"browser-{fmt}"
        man = export2.export(args.weights, str(Path(args.data) / "tokenizer.json"), fmt, d)
        files = sorted(d.iterdir())
        out[fmt] = {"download_bytes": sum(f.stat().st_size for f in files), "weight_bytes": man["total_bytes"],
                    "tokenizer_bytes": man["tokenizer"]["bytes"], "shards": len(man["shards"]),
                    "kv_cache_bytes_full_context": kv,
                    "engine_memory_bytes_estimate": man["total_bytes"] + kv}
    return out


PARITY_TURNS = ([("user", "Hello! I'm Thandiwe.")], [("user", "What's 7 plus 5?")],
                [("user", "My cat is called Biscuit"), ("assistant", "What a lovely name!"), ("user", "What's my cat called?")])
PARITY_BUF, PARITY_STEPS = 160, 24


def parity_fixture(x, args, st, tok, report):
    """Logits and greedy tokens from the int4-dequantised weights in float32 at highest precision.
    One case per chip (ranks 0-2), in a fixed [1, 160] buffer so XLA compiles a single graph."""
    import torch
    from boop import model2
    from training.common.loop import collect, write_rank
    set_matmul_precision = x.matmul_precision
    mine = []
    if x.rank < len(PARITY_TURNS):
        turns = PARITY_TURNS[x.rank]
        set_matmul_precision("highest")
        m = model2.Boop2()
        m.load_state_dict(st)
        m.to(x.device).eval()
        ids = tok.chat(turns)[0]
        assert len(ids) + PARITY_STEPS <= PARITY_BUF, "parity prompt too long for its buffer"
        buf = np.zeros((1, PARITY_BUF), np.int64)
        buf[0, :len(ids)] = ids
        n = len(ids)
        pos = torch.arange(PARITY_BUF, device=x.device)[None].int()
        first, out = None, []
        for _ in range(PARITY_STEPS):
            seg = torch.from_numpy((np.arange(PARITY_BUF) < n).astype(np.int32)[None]).to(x.device)
            with torch.no_grad():
                h, _ = m.hidden(torch.from_numpy(buf).to(x.device), pos, seg)
                lg = m.logits(h[:, n - 1]).float()[0].cpu()
            if first is None:
                first = lg
            nxt = int(lg.argmax())
            if nxt in (5, 1):
                break
            out.append(nxt)
            buf[0, n] = nxt
            n += 1
        top = torch.topk(first, 20)
        mine = [{"turns": turns, "prompt_ids": ids, "greedy_ids": out, "top_ids": top.indices.tolist(),
                 "top_logits": [round(float(v), 5) for v in top.values], "logit_l2": float(first.norm())}]
        set_matmul_precision("default")
        del m
    write_rank("parity", x.rank, mine)
    allr = collect(x, "parity")
    if x.rank == 0:
        report["parity_fixture"] = {"format": "int4", "precision": f"float32, matmul precision highest, {x.device.type}",
                                    "cases": [c for part in allr for c in part]}


def mode_test(x, args, report):
    from boop import bpe2
    import score
    plan = args.plan
    tok = bpe2.Bpe2(str(Path(args.data) / "tokenizer.json"))
    _, test = probe_sets()
    hist = historical(args.baselines)
    st = load_state(args.weights)
    b2 = Boop2Adapter(x, st, tok)
    b17 = Boop17Adapter(x, str(Path(args.baselines) / "boop-1.7.pt"), str(Path(args.baselines) / "tokenizer.json"))
    out = {}
    for setname, probes in (("boop2_test", test), ("historical_test", hist), ("supplementary", extra_set())):
        for ad in (b17, b2):
            rows = run_probes(x, ad, probes)
            if x.rank == 0:
                out.setdefault(setname, {})[ad.name] = {"summary": summarise(rows), "rows": rows}
                print(f"[{time.time() - T0:6.0f}s] {setname} {ad.name}", out[setname][ad.name]["summary"]["macro_sampled"], flush=True)
    eng = engine_with(x, st, plan)
    lik = heldout_bpb(x, None, args, "test", eng=eng)
    del eng
    same = same_text_likelihood(x, args, tok, b2, b17)
    speed = {ad.name: generation_speed(x, ad) for ad in (b17, b2)}
    mem = memorisation(x, args, b2, tok)
    if x.rank == 0:
        out["same_text_likelihood"] = same
        out["t4_generation_speed"] = speed
        for setname in [k for k in out if k in ("boop2_test", "historical_test", "supplementary")]:
            a, b = out[setname]["boop-1.7"]["rows"], out[setname]["boop-2"]["rows"]
            lo, hi = score.paired_bootstrap(a, b, "sampled")
            out[setname]["difference_macro_sampled"] = {
                "boop2_minus_boop17": round(score.macro(b)[0] - score.macro(a)[0], 4), "ci95": [round(lo, 4), round(hi, 4)]}
        pii = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b|\b\d{4,5}[\s-]?\d{6}\b")
        replies = [r for k in ("boop2_test", "historical_test", "supplementary") for row in out[k]["boop-2"]["rows"]
                   for r in [row["greedy_reply"]] + row["sampled_replies"]]
        out["private_data_in_replies"] = sum(bool(pii.search(r)) for r in replies)
        out["likelihood_boop2_test"] = lik
        out["memorisation"] = mem
        report.update(out)


CRITICAL = ("correction", "copy", "identity", "emotion")


def mode_final(x, args, report):
    """The single round-two final comparison (RULES.md): every listed Boop 2 system and Boop-1.7 on TEST, the historical
    set, the supplementary set and FINAL, scored once. Each Boop 2 system runs under its own decoding and under the
    baseline decoding; Boop-1.7 uses its own format. The last system listed is the release candidate: for it the run
    adds the paired differences against Boop-1.7, the critical-category check, the owner's targets on FINAL,
    memorisation and privacy probes, same-text likelihood and generation speed. Run it once only."""
    from boop import bpe2
    import score
    tok = bpe2.Bpe2(str(Path(args.data) / "tokenizer.json"))
    _, test = probe_sets()
    _, final = v2_sets()
    sets = (("final", final), ("boop2_test", test), ("historical_test", historical(args.baselines)),
            ("supplementary", extra_set()))
    systems = json.loads(args.final_systems)
    b17 = Boop17Adapter(x, str(Path(args.baselines) / "boop-1.7.pt"), str(Path(args.baselines) / "tokenizer.json"))
    out = {s: {} for s, _ in sets}
    for setname, probes in sets:
        rows = run_probes(x, b17, probes)
        if x.rank == 0:
            out[setname]["boop-1.7"] = {"summary": summarise(rows), "rows": rows}
    cand = None
    for s in systems:
        st = load_state(s["weights"])
        ad = Boop2Adapter(x, st, tok, system=bpe2.SYSTEM_PROMPTS[s.get("system_prompt", "v1")])
        decs = [("own", {k: v for k, v in (s.get("decoding") or {}).items() if k != "name"})]
        if s.get("decoding"):
            decs.append(("baseline", {}))
        for setname, probes in sets:
            for dname, d in decs:
                rows = run_probes(x, ad, probes, d or None)
                if x.rank == 0:
                    key = s["name"] if dname == "own" else s["name"] + " (baseline decoding)"
                    out[setname][key] = {"summary": summarise(rows), "rows": rows, "decoding": s.get("decoding") if dname == "own" else None}
                    print(f"[{time.time() - T0:6.0f}s] {setname} {key} {out[setname][key]['summary']['macro_sampled']}", flush=True)
        cand = (s, st, ad)
    s, st, ad = cand
    eng = engine_with(x, st, args.plan)
    lik = heldout_bpb(x, None, args, "test", eng=eng)
    del eng
    same = same_text_likelihood(x, args, tok, ad, b17)
    speed = {a.name: generation_speed(x, a) for a in (b17, ad)}
    mem = memorisation(x, args, ad, tok)
    if x.rank == 0:
        name = s["name"]
        diffs = {}
        for setname, _ in sets:
            a, b = out[setname]["boop-1.7"]["rows"], out[setname][name]["rows"]
            lo, hi = score.paired_bootstrap(a, b, "sampled")
            diffs[setname] = {"candidate_minus_boop17": round(score.macro(b)[0] - score.macro(a)[0], 4),
                              "ci95": [round(lo, 4), round(hi, 4)]}
        cat17 = out["boop2_test"]["boop-1.7"]["summary"]["categories_sampled"]
        catc = out["boop2_test"][name]["summary"]["categories_sampled"]
        crit = {k: {"boop-1.7": cat17[k], "candidate": catc.get(k), "gap_points": round(100 * (catc.get(k, 0) - cat17[k]), 1)}
                for k in cat17 if any(k.startswith(c) for c in CRITICAL)}
        fin = out["final"][name]
        fcat = fin["summary"]["categories_sampled"]
        replies = [r for row in fin["rows"] for r in row["sampled_replies"]]
        targets = {"final_macro_sampled": fin["summary"]["macro_sampled"],
                   "self_repetition_rate": round(score.self_repetition_rate(replies), 4),
                   "identity": fcat.get("identity"), "emotion": fcat.get("emotion"), "recall5": fcat.get("recall5"),
                   "goal": {"final_macro_sampled": "> 0.55", "self_repetition_rate": "< 0.05", "identity": "> 0.90",
                            "emotion": "> 0.80", "recall5": "> 0.35"}}
        pii = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b|\b\d{4,5}[\s-]?\d{6}\b")
        allrep = [r for k, _ in sets for row in out[k][name]["rows"] for r in [row["greedy_reply"]] + row["sampled_replies"]]
        report.update(out)
        report["candidate"] = s
        report["differences"] = diffs
        report["critical_categories_test"] = crit
        report["promotion"] = {
            "1_test_above_boop17_ci_above_0": diffs["boop2_test"]["ci95"][0] > 0,
            "2_no_critical_category_more_than_10_points_below": all(v["gap_points"] >= -10 for v in crit.values()),
            "3_browser_export_tests": "checked separately", "4_licences_privacy_checksums": "checked separately"}
        report["owner_targets_final"] = targets
        report["private_data_in_replies"] = sum(bool(pii.search(r)) for r in allrep)
        report["likelihood_test"] = lik
        report["same_text_likelihood"] = same
        report["t4_generation_speed"] = speed
        report["memorisation"] = mem


def _texts_for_likelihood(args, tok):
    """Identical text for both models: held-out TEST prose (6 documents per source, at most 2,000
    characters each, cut at a word) and 96 TEST dialogues (the first conversation of each row)."""
    from boop import bpe2
    from training.common import data as data2
    man = data2.load_manifest(args.data)
    prose, dialogues = [], []
    for name in sorted(k for k in man["packed"] if k.startswith("heldout.test.")):
        arr = data2.Arrays(args.data, name)
        got = 0
        for r in range(arr.rows):
            row, seg = np.asarray(arr.tokens[r]), np.asarray(arr.seg[r])
            for sid in np.unique(seg[seg > 0]):
                ids = [int(i) for i in row[seg == sid] if i >= len(bpe2.SPECIALS)]
                t = tok.decode(ids).strip()
                if len(t) < 400:
                    continue
                if len(t) > 2000:
                    t = t[:2000].rsplit(" ", 1)[0]
                prose.append({"source": name, "text": t})
                got += 1
                if got == 6:
                    break
            if got == 6:
                break
    arr = data2.Arrays(args.data, "sft.test")
    for r in range(arr.rows):
        if len(dialogues) == 96:
            break
        row, seg = np.asarray(arr.tokens[r]), np.asarray(arr.seg[r])
        sid = seg[seg > 0][0] if (seg > 0).any() else None
        if sid is None:
            continue
        ids = [int(i) for i in row[seg == sid]]
        turns, role, cur = [], None, []
        for i in ids:
            if i in (bpe2.SYSTEM, bpe2.USER, bpe2.ASSISTANT):
                role, cur = {bpe2.SYSTEM: "system", bpe2.USER: "user", bpe2.ASSISTANT: "assistant"}[i], []
            elif i == bpe2.END and role:
                turns.append((role, tok.decode(cur).strip()))
                role = None
            elif role:
                cur.append(i)
        turns = [(ro, " ".join(t.split())) for ro, t in turns if ro != "system" and t]
        while turns and turns[0][0] != "user":
            turns.pop(0)
        if len(turns) >= 2 and all(turns[i][0] == ("user", "assistant")[i % 2] for i in range(len(turns))):
            dialogues.append(turns[:len(turns) // 2 * 2][:8])
    return prose, dialogues


def _unknown(tok, ids, text):
    """Characters Boop-1.7's tokeniser cannot represent (none for its byte-level BPE)."""
    u = getattr(tok, "unk_id", None)
    return 0 if u is None else max(0, sum(i == u for i in ids) - text.count("?"))


def same_text_likelihood(x, args, tok, b2, b17):
    """Nats per UTF-8 byte (as bits per byte) of identical text under each model, each in its own
    tokeniser and chat format. Prose: every byte of each document. Dialogues: the assistant replies
    only (Boop 2 also predicts each reply's <|end|>, Boop-1.7 the newline that ends its line).
    Boop-1.7 sees at most its own window of preceding characters."""
    import torch
    from boop import bpe2
    from training.common.loop import collect, write_rank
    prose, dialogues = _texts_for_likelihood(args, tok)
    items = [("prose", p["source"], p["text"]) for p in prose] + [("dialogue", "sft.test", d) for d in dialogues]
    mine = items[x.rank::x.world]
    d = x.device

    def nll_b2(ids, mask):
        ids = ids[:1024]
        mask = mask[:1024]
        t = torch.tensor([ids], device=d)
        T = t.shape[1]
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16, enabled=d.type == "cuda"):
            h, _ = b2.m.hidden(t, torch.arange(T, device=d, dtype=torch.int32)[None], torch.ones(1, T, dtype=torch.int32, device=d))
            lg = b2.m.logits(h[0, :-1]).float()
        lp = torch.log_softmax(lg, -1).gather(1, t[0, 1:, None])[:, 0]
        w = torch.tensor(mask[1:], device=d, dtype=torch.float32)
        return float(-(lp * w).sum())

    def nll_17(ids, mask):
        B = b17.block
        tot = 0.0
        half = B // 2
        s = 0
        while True:
            win = ids[s:s + B]
            t = torch.tensor([win], device=d)
            with torch.no_grad():
                lg, _ = b17.m(t)
            lp = torch.log_softmax(lg[0, :-1].float(), -1).gather(1, t[0, 1:, None])[:, 0]
            lo = 0 if s == 0 else half - 1
            w = torch.tensor(mask[s + 1:s + len(win)], device=d, dtype=torch.float32)
            tot += float(-(lp[lo:] * w[lo:]).sum())
            if s + B >= len(ids):
                break
            s += half
        return tot

    res = []
    for kind, src, item in mine:
        if kind == "prose":
            nbytes = len(item.encode())
            i2 = [bpe2.EOT] + tok.encode(item)
            n2 = nll_b2(i2, [1] * len(i2)) if len(i2) <= 1024 else None
            t17 = "\n" + item.replace("\n", " ")
            i17 = b17.tok.encode(t17)
            unk = _unknown(b17.tok, i17, t17)
            n17 = nll_17(i17, [1] * len(i17))
        else:
            nbytes = sum(len(t.encode()) for ro, t in item if ro == "assistant")
            i2, m2 = tok.chat(item, add_generation_prompt=False)
            n2 = nll_b2(i2, m2) if len(i2) <= 1024 else None
            i17, m17 = [], []
            for ro, t in item:
                head = "User: " if ro == "user" else "Boop:"
                body = (" " + t if ro == "assistant" else t) + "\n"
                a, b = b17.tok.encode(head), b17.tok.encode(body)
                i17 += a + b
                m17 += [0] * len(a) + [int(ro == "assistant")] * len(b)
            unk = _unknown(b17.tok, i17, "".join(t for ro, t in item))
            n17 = nll_17(i17, m17)
        res.append({"kind": kind, "source": src, "bytes": nbytes, "boop2_nats": n2, "boop17_nats": n17, "boop17_unknown_chars": unk})
    write_rank("same", x.rank, res)
    allr = collect(x, "same")
    if x.rank != 0:
        return None
    rows = [r for part in allr for r in part if r["boop2_nats"] is not None]
    out = {}
    for kind in ("prose", "dialogue"):
        rs = [r for r in rows if r["kind"] == kind]
        b = sum(r["bytes"] for r in rs)
        out[kind] = {"items": len(rs), "bytes": b,
                     "boop2_bits_per_byte": round(sum(r["boop2_nats"] for r in rs) / math.log(2) / max(b, 1), 4),
                     "boop17_bits_per_byte": round(sum(r["boop17_nats"] for r in rs) / math.log(2) / max(b, 1), 4),
                     "boop17_unknown_char_rate": round(sum(r["boop17_unknown_chars"] for r in rs) / max(b, 1), 5)}
        if kind == "prose":
            out[kind]["by_source"] = {}
            for src in sorted({r["source"] for r in rs}):
                q = [r for r in rs if r["source"] == src]
                bb = sum(r["bytes"] for r in q)
                out[kind]["by_source"][src] = {"boop2": round(sum(r["boop2_nats"] for r in q) / math.log(2) / bb, 4),
                                               "boop17": round(sum(r["boop17_nats"] for r in q) / math.log(2) / bb, 4)}
    return out


def generation_speed(x, ad, tokens=100):
    """Single-conversation greedy decoding on one T4 with this evaluator's full-recompute loop (no
    key/value cache, as eval2 generates): a lower bound on server speed, not browser speed."""
    import torch
    if x.rank != 0:
        return None
    pr = ad.prompt([], "Tell me a story about a lighthouse keeper.")
    limit = min(BUF, getattr(ad, "block", BUF))
    ids = np.zeros((1, limit), np.int64)
    ids[0, :len(pr)] = pr
    lens = np.array([len(pr)])
    ad.last_logits(ids, lens)
    torch.cuda.synchronize() if x.device.type == "cuda" else None
    t0, n = time.time(), 0
    while n < tokens and lens[0] < limit:
        nxt = int(np.argmax(ad.last_logits(ids, lens)[0]))
        ids[0, lens[0]] = nxt
        lens[0] += 1
        n += 1
    return {"tokens": n, "seconds": round(time.time() - t0, 3), "tokens_per_second": round(n / (time.time() - t0), 1),
            "buffer": limit, "note": "full recompute per token, batch 1, one T4"}


def memorisation(x, args, ad, tok):
    """Greedy continuation of 64-token prompts from 160 training documents: exact 64-token copies."""
    from training.common import data as data2
    arr = data2.Arrays(args.data, "pretrain.train")
    rng = np.random.default_rng(99)
    picks = []
    for _ in range(200_000):  # documents start with <|endoftext|> (id 1) at a segment boundary
        if len(picks) == 160:
            break
        r = int(rng.integers(arr.rows))
        row = np.asarray(arr.tokens[r])
        seg = np.asarray(arr.seg[r])
        starts = np.flatnonzero((row == 1) & np.r_[True, seg[1:] != seg[:-1]])
        for i in starts[:1]:
            if i + 129 <= len(row) and (seg[i:i + 129] == seg[i]).all():
                picks.append(row[i:i + 129].astype(np.int64))
    mine = picks[x.rank::x.world]
    copied, prefix = 0, []
    B = len(mine)
    ids = np.zeros((B, 256), np.int64)
    lens = np.full(B, 64, np.int64)
    for i, p in enumerate(mine):
        ids[i, :64] = p[:64]
    outs = [[] for _ in mine]
    for _ in range(64 if B else 0):
        lg = ad.last_logits(ids, lens)
        for i in range(B):
            nxt = int(np.argmax(lg[i]))
            outs[i].append(nxt)
            ids[i, lens[i]] = nxt
            lens[i] += 1
    for i, p in enumerate(mine):
        truth = p[64:128].tolist()
        n = 0
        while n < 64 and outs[i][n] == truth[n]:
            n += 1
        prefix.append(n)
        copied += n == 64
    from training.common.loop import collect, write_rank
    write_rank("mem", x.rank, {"copied": copied, "prefix": prefix})
    allr = collect(x, "mem")
    if x.rank != 0:
        return None
    pre = [v for a in allr for v in a["prefix"]] or [0]
    return {"documents": sum(len(a["prefix"]) for a in allr), "exact_64_token_copies": sum(a["copied"] for a in allr),
            "mean_matching_prefix_tokens": round(sum(pre) / len(pre), 2), "max_matching_prefix_tokens": max(pre)}


def worker(*a):
    args = a[-1]
    from training.common import config
    args.plan = config.load(args.model, args.hardware or {"gpu": "t4x2", "tpu": "v5e-8"}[args.backend])
    if args.backend == "tpu":
        from training.tpu.backend import X
    else:
        from training.gpu.backend import G as X
    x = X(args.plan)
    report = {"mode": args.mode, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    {"dev": mode_dev, "dev2": mode_dev2, "quant": mode_quant, "test": mode_test, "final": mode_final}[args.mode](x, args, report)
    x.barrier("eval-done")
    if x.rank == 0:
        report["seconds"] = round(time.time() - T0)
        (Path(args.out) / (args.report_name or f"eval_{args.mode}.json")).write_text(json.dumps(report, indent=1, default=str))
        print("written", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["dev", "dev2", "quant", "test", "final"], required=True)
    ap.add_argument("--final-systems", help="final: JSON list of Boop 2 systems {name, weights, system_prompt, decoding}; the last is the candidate")
    ap.add_argument("--decodings", help="JSON list of decoding settings for dev2, each with a name")
    ap.add_argument("--formats", default="int8,int4", help="quant: browser formats to compare with float32")
    ap.add_argument("--report-name", help="output file name (default eval_<mode>.json)")
    ap.add_argument("--trim-pad", action="store_true",
                    help="generation computes only up to the longest live row (faster; see generate())")
    ap.add_argument("--system-prompt", default="v1",
                    help="system prompt version (bpe2.SYSTEM_PROMPTS) for the Boop 2 candidates; the reference model keeps v1")
    ap.add_argument("--reference-weights", help="dev2: score every reply's NLL under this fixed Boop 2 model too")
    ap.add_argument("--distortion", action="store_true",
                    help="dev2: also score each sampled reply's NLL under the unmodified model")
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--weights")
    ap.add_argument("--weights-glob", default="/kaggle/input/**/snapshots/*.pt")
    ap.add_argument("--baselines")
    ap.add_argument("--backend", choices=["gpu", "tpu"], required=True)
    ap.add_argument("--model", default="boop-2")
    ap.add_argument("--hardware", help="default: t4x2 for gpu, v5e-8 for tpu")
    args = ap.parse_args()
    if args.weights:  # a kernel attaches earlier outputs under paths it cannot name
        args.weights = one_file(args.weights)
    if args.final_systems:  # fail before any generation if a listed system's weights are missing or ambiguous
        args.final_systems = json.dumps([dict(s, weights=one_file(s["weights"])) for s in json.loads(args.final_systems)])
    if args.backend == "gpu":  # already one process per GPU under torchrun
        worker(args)
        return
    import torch_xla
    if hasattr(torch_xla, "launch"):
        torch_xla.launch(worker, args=(args,))
    else:
        import torch_xla.distributed.xla_multiprocessing as xmp
        xmp.spawn(worker, args=(args,), nprocs=None)


if __name__ == "__main__":
    main()
