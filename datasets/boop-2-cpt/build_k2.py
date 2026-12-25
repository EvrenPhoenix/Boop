"""Boop 2 continued pre-training k2 data (21 December 2026): broad everyday knowledge and arithmetic practice for the
TPU run the owner authorised. Runs on a Kaggle CPU session; nothing here trains a model.

    python -I datasets/boop-2-cpt/build_k2.py --base <boop2-data-build data dir> --raw /tmp/k2-raw --download \\
        --out /kaggle/working/data

Sources (pinned files with verified SHA-256):
  fineweb_edu   HuggingFaceFW/fineweb-edu sample/10BT, first files (educational web pages; card licence ODC-BY)
  simplewiki    wikimedia/wikipedia 20231101.simple, all of it, twice (CC BY-SA 4.0 and GFDL)
  wiki          wikimedia/wikipedia 20231101.en, the first files (lowest page ids: the core articles), leads only
  arith         arithmetic practice written by a program (every answer computed); operand pairs seen in development
                probes are never generated (boop_voice.SEEN_SUMS)

The owner set the licence-verification rule aside for this round (DIRECTIVE.md, 21 December 2026); both external
sources are openly licensed in any case. Every document is cleaned and redacted (e-mail addresses, phone numbers,
secrets) with the first build's filters, and dropped if it shares an 8-word sequence with any frozen probe set.

Outputs (as the k1 build): cpt.train, replay.train (first-build pre-training rows), heldout.dev.<source> (k2 sources
never trained on, and the first build's held-out prose), sft.dev, tokenizer.json, samples.jsonl, build-summary.json,
manifest.json and SHA256SUMS.txt.
"""

import argparse
import hashlib
import json
import os
import random
import re
import sys
import time
import urllib.request
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "datasets/boop-2"))
sys.path.insert(0, str(ROOT / "datasets/boop-2-chat"))
from boop import bpe2  # noqa: E402
import filters as F  # noqa: E402

SEED = 20261221
T0 = time.time()
CAPS = {"fineweb_edu": 1_300_000_000, "wiki": 550_000_000, "simplewiki": 200_000_000, "arith": 40_000_000}
REPEAT = {"simplewiki": 2}
REPLAY_ROWS = 48_000
WIKI_TAIL = re.compile(r"\n(?:References|See also|External links|Notes|Further reading|Bibliography|Sources)\s*\n")
PROBE = {}


def say(*a):
    print(f"[{time.time() - T0:7.0f}s]", *a, flush=True)


def download(spec, raw, do):
    paths = []
    for f in spec["files"]:
        p = raw / f["path"].replace("/", "__")
        if do and not (p.exists() and p.stat().st_size == f["size"]):
            for attempt in range(6):
                try:
                    tmp = p.with_suffix(".part")
                    with urllib.request.urlopen(f["url"], timeout=120) as r, open(tmp, "wb") as w:
                        while True:
                            b = r.read(1 << 22)
                            if not b:
                                break
                            w.write(b)
                    os.replace(tmp, p)
                    break
                except Exception as e:  # noqa: BLE001
                    say("retry", f["path"], type(e).__name__, str(e)[:80])
                    time.sleep(min(120, 10 * 2 ** attempt))
        h = hashlib.sha256()
        with open(p, "rb") as fh:
            for c in iter(lambda: fh.read(1 << 22), b""):
                h.update(c)
        if h.hexdigest() != f["sha256"]:
            sys.exit(f"checksum mismatch: {f['path']}")
        paths.append(p)
    say("verified", spec["dataset"], len(paths), "files")
    return paths


def records(src, paths):
    import pyarrow.parquet as pq
    cols = ["id", "text"] + (["title"] if src != "fineweb_edu" else [])
    for p in paths:
        for batch in pq.ParquetFile(p).iter_batches(batch_size=2048, columns=cols):
            d = batch.to_pydict()
            for i in range(len(d["text"])):
                yield src, str(d["id"][i]), (d.get("title") or [None] * len(d["text"]))[i], d["text"][i]


def _init(probe):
    PROBE.update(probe)


def _clean(args):
    src, rid, title, text = args
    text = F.clean_text(text or "")
    if src in ("wiki", "simplewiki"):
        m = WIKI_TAIL.search(text)
        if m:
            text = text[:m.start()]
        words = text.split()
        if src == "wiki" and len(words) > 1500:
            cut = text.rfind("\n", 0, len(" ".join(words[:1500])))
            text = text[:cut] if cut > 0 else " ".join(words[:1500])
        if title:
            text = f"{title}\n\n{text}"
    elif len(text.split()) > 3000:
        text = " ".join(text.split()[:3000])
    if len(text.split()) < (60 if src == "simplewiki" else 120):
        return {"reject": "short"}
    text, nred = F.redact(text)
    if F.shingles(text, 8) & PROBE["shingles"]:
        return {"reject": "evaluation-overlap"}
    dev = int(hashlib.sha1(f"{src}:{rid}".encode()).hexdigest(), 16) % 1000 < 2
    return {"text": text, "dev": dev, "red": nred}


def arith_docs(target_tokens, rng):
    """Arithmetic practice as plain text. Every answer is computed here."""
    import boop_voice as V
    out, est = [], 0
    while est < target_tokens:
        lines = []
        kind = rng.random()
        if kind < 0.15:
            n = rng.randint(2, 12)
            lines.append(f"The {n} times table")
            for k in range(1, 13):
                if not V.seen("*", k, n):
                    lines.append(f"{k} × {n} = {k * n}")
        else:
            for _ in range(rng.randint(20, 40)):
                op = rng.choice("+-*/dh")
                if op == "+":
                    a, b = rng.randint(0, 100 if rng.random() < 0.8 else 1000), rng.randint(0, 100)
                    if V.seen("+", a, b):
                        continue
                    lines.append(rng.choice([f"{a} + {b} = {a + b}", f"{a} plus {b} equals {a + b}.",
                                             f"Q: What is {a} plus {b}? A: {a + b}", f"Adding {a} and {b} gives {a + b}."]))
                elif op == "-":
                    a = rng.randint(1, 100 if rng.random() < 0.8 else 1000)
                    b = rng.randint(0, a)
                    if V.seen("-", a, b):
                        continue
                    lines.append(rng.choice([f"{a} - {b} = {a - b}", f"{a} minus {b} equals {a - b}.",
                                             f"Q: What is {a} take away {b}? A: {a - b}"]))
                elif op == "*":
                    a, b = rng.randint(0, 12), rng.randint(0, 12)
                    if V.seen("*", a, b):
                        continue
                    lines.append(rng.choice([f"{a} × {b} = {a * b}", f"{a} x {b} = {a * b}", f"{a} times {b} is {a * b}.",
                                             f"Q: What is {a} multiplied by {b}? A: {a * b}"]))
                elif op == "/":
                    b, c = rng.randint(1, 12), rng.randint(0, 12)
                    if V.seen("/", b * c, b):
                        continue
                    lines.append(rng.choice([f"{b * c} ÷ {b} = {c}", f"{b * c} divided by {b} is {c}.",
                                             f"Q: What is {b * c} divided by {b}? A: {c}"]))
                elif op == "d":
                    a = rng.randint(1, 100)
                    if V.seen("double", a, 0):
                        continue
                    lines.append(rng.choice([f"Double {a} is {2 * a}.", f"Twice {a} is {2 * a}."]))
                else:
                    a = rng.randint(1, 100)
                    if V.seen("half", 2 * a, 0):
                        continue
                    lines.append(f"Half of {2 * a} is {a}.")
        text = "\n".join(lines)
        out.append(text)
        est += len(text) // 3
    return out


def main():
    import build as B
    import build_chat as BC
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="the first build's data folder")
    ap.add_argument("--raw", required=True)
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--replay-rows", type=int, default=REPLAY_ROWS)
    a = ap.parse_args()
    raw, base, out = Path(a.raw), Path(a.base), Path(a.out)
    raw.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    base_man = json.loads((base / "manifest.json").read_text())
    tok = bpe2.Bpe2(str(base / "tokenizer.json"), expect_vocab=None)
    if hashlib.sha256((base / "tokenizer.json").read_bytes()).hexdigest() != base_man["tokenizer"]["sha256"]:
        sys.exit("base tokeniser does not match its manifest")
    seq = int(base_man["seq"])
    pj = json.loads((ROOT / "evaluations/boop-2/probe_ngrams.json").read_text())
    probe = {"shingles": set(pj["shingles8"])}
    fw = json.loads((HERE / "fineweb_edu_files.json").read_text())
    wk = json.loads((HERE / "wikipedia_files.json").read_text())
    fw_paths = download(fw, raw, a.download)
    wk_paths = download(wk, raw, a.download)
    simple = [p for p, f in zip(wk_paths, wk["files"]) if ".simple/" in f["path"]]
    en = [p for p, f in zip(wk_paths, wk["files"]) if ".en/" in f["path"]]
    st = Counter()
    docs = {"train": [], "dev": []}
    est = Counter()

    def tokenise(texts):
        res = []
        for i in range(0, len(texts), 512):
            chunk = texts[i:i + 512]
            parts, owner = [], []
            for j, t in enumerate(chunk):
                for piece in B.pieces(t):
                    parts.append(piece)
                    owner.append(j)
            enc = tok.encode_batch(parts)
            ids = [[] for _ in chunk]
            for j, e in zip(owner, enc):
                ids[j].extend(e)
            res += [np.asarray([bpe2.EOT] + x, dtype=np.uint16) for x in ids]
        return res

    with Pool(os.cpu_count(), initializer=_init, initargs=(probe,)) as pool:
        for src, paths in (("simplewiki", simple), ("wiki", en), ("fineweb_edu", fw_paths)):
            buf = {"train": [], "dev": []}
            for res in pool.imap(_clean, records(src, paths), chunksize=64):
                if "reject" in res:
                    st[f"{src}:{res['reject']}"] += 1
                    continue
                sp = "dev" if res["dev"] else "train"
                if sp == "train" and est[src] >= CAPS[src]:
                    st[f"{src}:over-cap"] += 1
                    continue
                st[f"{src}:kept:{sp}"] += 1
                st["redactions"] += res["red"]
                buf[sp].append(res["text"])
                if len(buf[sp]) >= 4096:
                    arrs = tokenise(buf[sp])
                    if sp == "train":
                        est[src] += sum(len(x) for x in arrs)
                    docs[sp] += [(src, x) for x in arrs]
                    buf[sp] = []
                if est[src] >= CAPS[src]:  # cap reached: stop reading this source
                    break
            for sp in ("train", "dev"):
                if buf[sp]:
                    arrs = tokenise(buf[sp])
                    if sp == "train":
                        est[src] += sum(len(x) for x in arrs)
                    docs[sp] += [(src, x) for x in arrs]
            say(src, "train tokens", est[src], {k: v for k, v in st.items() if k.startswith(src + ":")})
    rng = random.Random(SEED)
    arith = arith_docs(CAPS["arith"], rng)
    ok = [t for t in arith if not (F.shingles(t, 8) & probe["shingles"])]
    st["arith:evaluation-overlap"] = len(arith) - len(ok)
    st["arith:kept:train"] = len(ok)
    for x in tokenise(ok):
        docs["train"].append(("arith", x))
        est["arith"] += len(x)
    say("arith tokens", est["arith"])
    train = docs["train"] + [d for d in docs["train"] if d[0] in REPEAT] * (REPEAT["simplewiki"] - 1)
    order = np.random.default_rng(SEED).permutation(len(train))

    def pack(name, items):
        arrs = [x for _, x in items]
        total = sum(len(x) for x in arrs)
        info = B.pack_stream(out, name, arrs, total)
        info["documents"] = len(arrs)
        by = Counter()
        for s, x in items:
            by[s] += int(len(x))
        info["by_source_tokens"] = dict(by)
        return info

    assert seq == B.SEQ, (seq, B.SEQ)
    packed = {"cpt.train": pack("cpt.train", [train[i] for i in order])}
    say("packed cpt.train", packed["cpt.train"])
    for src in ("fineweb_edu", "wiki", "simplewiki"):
        items = [d for d in docs["dev"] if d[0] == src]
        if not items:
            continue
        name = f"heldout.dev.k2_{src}"
        packed[name] = pack(name, items)
        if packed[name]["rows"] > 64:
            BC.copy_rows(out, out, name, name + ".tmp", list(range(64)))
            for suf in ("tokens", "seg"):
                os.replace(out / f"{name}.tmp.{suf}.npy", out / f"{name}.{suf}.npy")
            packed[name]["rows"] = 64
    n_pre = base_man["packed"]["pretrain.train"]["rows"]
    rows = sorted(np.random.default_rng(SEED).choice(n_pre, size=min(a.replay_rows, n_pre), replace=False).tolist())
    BC.copy_rows(base, out, "pretrain.train", "replay.train", rows)
    packed["replay.train"] = {"rows": len(rows), "source_rows_sha256": hashlib.sha256(json.dumps(rows).encode()).hexdigest()}
    for k in sorted(base_man["packed"]):
        if k.startswith("heldout.dev."):
            n = min(64, base_man["packed"][k]["rows"])
            BC.copy_rows(base, out, k, k, list(range(n)))
            packed[k] = {"rows": n}
    n = min(512, base_man["packed"]["sft.dev"]["rows"])
    BC.copy_rows(base, out, "sft.dev", "sft.dev", list(range(n)))
    packed["sft.dev"] = {"rows": n}
    (out / "tokenizer.json").write_bytes((base / "tokenizer.json").read_bytes())
    with open(out / "samples.jsonl", "w", encoding="utf-8") as f:
        for i in order[:60]:
            s, x = train[i]
            f.write(json.dumps({"source": s, "text": tok.decode([int(v) for v in x[:400]])}, ensure_ascii=False) + "\n")
    summary = {"seed": SEED, "seq": seq, "caps_tokens": CAPS, "repeat": REPEAT, "train_tokens": dict(est),
               "sources": {"fineweb_edu": {k: fw[k] for k in ("dataset", "revision", "licence")},
                           "wikipedia": {k: wk[k] for k in ("dataset", "revision", "licence")},
                           "arith": "computed by build_k2.arith_docs; development-probe operand pairs excluded"},
               "licence_note": "owner set licence verification aside for this round (DIRECTIVE.md, 21 December 2026)",
               "filter_stats": dict(sorted(st.items())), "packed": packed,
               "base_manifest_sha256": B.sha256_file(base / "manifest.json"),
               "probe_ngrams_sha256": B.sha256_file(ROOT / "evaluations/boop-2/probe_ngrams.json"),
               "seconds": round(time.time() - T0)}
    (out / "build-summary.json").write_text(json.dumps(summary, indent=1))
    man = {"format": 1, "seed": SEED, "seq": seq, "code_sha256": os.environ.get("BOOP_CODE_SHA256"),
           "tokenizer": base_man["tokenizer"], "round_trip_ok": base_man["round_trip_ok"], "token_bytes": base_man["token_bytes"],
           "packed": packed, "base_data": {"manifest_sha256": summary["base_manifest_sha256"]}, "summary": "build-summary.json"}
    (out / "manifest.json").write_text(json.dumps(man, indent=1))
    with open(out / "SHA256SUMS.txt", "w") as f:
        for p in sorted(out.iterdir()):
            if p.is_file() and p.name != "SHA256SUMS.txt":
                f.write(f"{B.sha256_file(p)}  {p.name}\n")
    say("done", json.dumps({k: v.get("rows") for k, v in packed.items()}))


if __name__ == "__main__":
    main()
