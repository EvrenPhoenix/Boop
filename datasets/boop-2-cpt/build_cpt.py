"""Boop 2 round two: data for a small, targeted continued pre-training (CPT) from the original
general-training checkpoint. Runs on a Kaggle CPU session; nothing here trains a model.

    python -I datasets/boop-2-cpt/build_cpt.py --raw <boop2-data-acquire raw dir> \\
        --base <boop2-data-build data dir> --openstax-raw /tmp/openstax --download --out /kaggle/working/data

What it builds
  cpt.train            the 'focus' set: documents from sources already admitted to the first build
                       (same pinned downloads, same licence, quality, redaction and evaluation-overlap
                       filters, same train/dev/test split keys) that are written at an everyday reading
                       level about everyday knowledge, science, geography, maths and common sense, plus
                       two CC BY 4.0 OpenStax books (pinned files, verified hashes)
  replay.train         rows sampled from the first build's pretrain.train, mixed in by the trainer to
                       guard against forgetting
  heldout.dev.<src>    the first build's held-out prose (forgetting check), copied unchanged
  heldout.dev.focus    focus documents from the first build's *dev* split (never trained on)
  sft.dev              the first build's dialogue dev rows (watched, not optimised)

The selection is a fixed rule (reading grade, length, topic-word density, a short list of advanced
subjects to skip). It never looks at evaluation answers; documents sharing an 8-word sequence with
any frozen probe (DEV, DEV2, FINAL, TEST, supplementary) are dropped, as in the first build.
"""

import argparse
import gzip
import hashlib
import json
import os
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

SEED = 20261218
T0 = time.time()

# Token caps for the focus set (train split). Sources and their licences are those of the first build.
CAPS = {"libretexts": 25_000_000, "pressbooks": 25_000_000, "oercommons": 8_000_000, "news": 12_000_000,
        "foodista": 1_500_000}
UPSTREAM = {"libretexts": "common-pile/libretexts_filtered", "pressbooks": "common-pile/pressbooks_filtered",
            "oercommons": "common-pile/oercommons_filtered", "news": "common-pile/news_filtered",
            "foodista": "common-pile/foodista_filtered"}
OPENSTAX_REPEAT = 2
REPLAY_ROWS = 48_000

# Topic words: everyday knowledge, nature and science, geography, maths and measurement, the body,
# food and home life. Density per 1,000 words is one of the selection signals.
TOPIC = frozenset("""
animal animals plant plants tree trees flower seed seeds leaf leaves insect insects bird birds fish mammal mammals
reptile reptiles water air soil rock rocks earth sun moon star stars planet planets orbit gravity energy heat light
sound electricity magnet force motion speed weather rain snow wind cloud clouds storm climate season seasons summer
winter spring autumn temperature ocean oceans sea seas river rivers lake mountain mountains desert forest island
continent continents country countries capital city cities town village map population border coast north south
east west europe africa asia america australia antarctica number numbers add addition subtract subtraction multiply
multiplication divide division fraction fractions decimal percent percentage measure measurement length weight
metre metres kilometre kilometres kilogram kilograms gram grams litre litres hour hours minute minutes second
seconds day days week weeks month months year years shape shapes triangle square circle rectangle angle area
volume body heart lungs blood bone bones muscle muscles brain skin teeth health healthy food foods cook cooking
recipe bread milk fruit vegetables egg eggs sugar salt kitchen home family friend friends school money shop
safety fire ice steam gas liquid solid melt freeze boil grow grows growth food chain habitat nest
""".split())
ADVANCED_URL = re.compile(r"quantum|graduate|advanced|organic|physical_chemistry|biochem|mathematical_logic|"
                          r"linear_algebra|abstract|differential|real_analysis|topology|theoretical|statistical_mechanics|"
                          r"thermodynamics|electrodynamics|numerical|proof|nursing|pharmac|law|accounting|finance|"
                          r"programming|computer_science|engineering", re.I)
WORD = re.compile(r"[A-Za-z']+")
SENT = re.compile(r"[.!?]+(?:\s|$)")


def say(*a):
    print(f"[{time.time() - T0:7.0f}s]", *a, flush=True)


def syllables(w):
    w = w.lower().strip("'")
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(1, n)


def reading_grade(text):
    """Flesch-Kincaid grade level (approximate syllable count)."""
    words = WORD.findall(text)
    if not words:
        return 99.0
    sents = max(1, len(SENT.findall(text)))
    syl = sum(syllables(w) for w in words)
    return 0.39 * len(words) / sents + 11.8 * syl / len(words) - 15.59


def topic_density(text):
    words = [w.lower() for w in WORD.findall(text)]
    return 1000.0 * sum(w in TOPIC for w in words) / max(1, len(words))


def focus_reason(text, url, rule, src=None):
    """None if the document is kept for the focus set, else a short reason."""
    if url and ADVANCED_URL.search(url):
        return "advanced-subject"
    n = len(WORD.findall(text))
    if n < rule["min_words"]:
        return "short"
    g = reading_grade(text)
    if g > rule.get("max_grade_by_source", {}).get(src, rule["max_grade"]):
        return "reading-grade"
    if topic_density(text) < rule["min_topic_per_1000"]:
        return "off-topic"
    return None


RULE = {"min_words": 250, "max_grade": 10.5, "min_topic_per_1000": 18.0,
        # textbook prose runs a grade or two higher than news at the same level of difficulty
        "max_grade_by_source": {"libretexts": 12.0, "pressbooks": 12.0, "oercommons": 12.0}}


def _work(args):
    """Worker: the first build's admission for one record, then the focus rule."""
    import build as B
    src, line = args
    res = B.process_line((src, line, None))
    if "reject" in res:
        return {"reject": res["reject"]}
    try:
        meta = json.loads(line).get("metadata") or {}
    except ValueError:
        meta = {}
    url = str(meta.get("url") or meta.get("book_url") or "")
    why = focus_reason(res["text"], url, RULE, src)
    if why:
        return {"reject": "focus:" + why}
    return {"text": res["text"], "key": res["key"], "nk": res["nk"], "attr": res["attr"]}


# ------------------------------------------------------------------------------------- OpenStax
MATH = re.compile(r"<m:math\b.*?</m:math>", re.S)


def cnxml_text(xml):
    """Plain text from an OpenStax CNXML module: titles and paragraphs, maths flattened to its symbols,
    figures, media and metadata dropped."""
    xml = re.sub(r"<metadata\b.*?</metadata>", " ", xml, flags=re.S)
    xml = re.sub(r"<(?:media|figure|image)\b.*?</(?:media|figure|image)>", " ", xml, flags=re.S)
    xml = MATH.sub(lambda m: " " + " ".join(re.findall(r">([^<>]+)<", m.group(0))) + " ", xml)
    xml = re.sub(r"</(?:para|title|item|list|equation|note|exercise|problem|solution|section|table|row)>", "\n", xml)
    xml = re.sub(r"<[^>]+>", " ", xml)
    import html
    txt = html.unescape(xml)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in txt.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def openstax_docs(raw, spec, download):
    out = []
    for name, s in spec.items():
        d = Path(raw) / name.replace("/", "__")
        d.mkdir(parents=True, exist_ok=True)
        for f in s["files"]:
            p = d / f["path"].replace("/", "__")
            if download and not p.exists():
                with urllib.request.urlopen(s["raw_base"] + f["path"], timeout=120) as r:
                    p.write_bytes(r.read())
            if hashlib.sha256(p.read_bytes()).hexdigest() != f["sha256"]:
                sys.exit(f"checksum mismatch: {name} {f['path']}")
            if f["path"].startswith("modules/"):
                t = F.clean_text(cnxml_text(p.read_text(encoding="utf-8")))
                if len(t) >= 400:
                    out.append({"source": name, "path": f["path"], "text": t})
    return out


# ------------------------------------------------------------------------------------- packing
def tokenise_docs(tok, texts):
    import build as B
    for text in texts:
        ids = [i for part in tok.encode_batch(list(B.pieces(text))) for i in part]
        yield np.asarray([bpe2.EOT] + ids, dtype=np.uint16)


def main():
    import build as B
    import build_chat as BC
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, help="the first build's verified raw download folder")
    ap.add_argument("--base", required=True, help="the first build's data folder")
    ap.add_argument("--openstax-raw", required=True)
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default="/tmp/boop-cpt-work")
    ap.add_argument("--first-sources", default=str(ROOT / "datasets/boop-2/sources.json"))
    ap.add_argument("--openstax-spec", default=str(HERE / "openstax_files.json"))
    ap.add_argument("--replay-rows", type=int, default=REPLAY_ROWS)
    a = ap.parse_args()
    raw, base, out, work = Path(a.raw), Path(a.base), Path(a.out), Path(a.work)
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    base_man = json.loads((base / "manifest.json").read_text())
    tok = bpe2.Bpe2(str(base / "tokenizer.json"), expect_vocab=None)  # identity checked by hash below
    if hashlib.sha256((base / "tokenizer.json").read_bytes()).hexdigest() != base_man["tokenizer"]["sha256"]:
        sys.exit("base tokeniser does not match its manifest")
    seq = int(base_man["seq"])
    first = json.loads(Path(a.first_sources).read_text())
    pj = json.loads((ROOT / "evaluations/boop-2/probe_ngrams.json").read_text())
    probe = {"shingles": set(pj["shingles8"]), "messages": set(pj["messages"])}
    st = Counter()

    # 1. focus documents from the first build's pinned downloads (re-verified)
    texts = {"train": [], "dev": []}
    tokens_est = Counter()
    seen = set()
    attrib = gzip.open(out / "attribution.csv.gz", "wt", encoding="utf-8")
    import csv
    aw = csv.writer(attrib)
    aw.writerow(["source", "licence", "title", "author", "url"])
    with Pool(os.cpu_count(), initializer=B._init_worker, initargs=(probe,)) as pool:
        for src, ds in UPSTREAM.items():
            s = first["sources"][ds]
            files = [raw / ds.replace("/", "__") / f["path"].replace("/", "__") for f in s["files"]]
            for p, f in zip(files, s["files"]):
                if B.sha256_file(p) != f["sha256"]:
                    sys.exit(f"checksum mismatch: {ds} {f['path']}")
            gen = ((src, line) for line in B.interleave(B.read_jsonl_gz(p) for p in files))
            for res in pool.imap(_work, gen, chunksize=16):
                st[f"{src}:seen"] += 1
                if "reject" in res:
                    st[f"{src}:rejected:{res['reject']}"] += 1
                    continue
                if res["nk"] in seen:
                    st[f"{src}:duplicate-text"] += 1
                    continue
                seen.add(res["nk"])
                sp = F.split_of(res["key"])  # the first build's split: test documents never used
                if sp == "test":
                    st[f"{src}:test-split-skipped"] += 1
                    continue
                if sp == "train" and tokens_est[src] >= CAPS[src]:
                    st[f"{src}:over-cap"] += 1
                    continue
                texts[sp].append((src, res["text"], res["key"]))
                if sp == "train":
                    tokens_est[src] += len(res["text"]) // 4
                    if res["attr"]:
                        aw.writerow(res["attr"])
                st[f"{src}:kept:{sp}"] += 1
            say("focus", src, {k: v for k, v in st.items() if k.startswith(src + ":")})
    spec = json.loads(Path(a.openstax_spec).read_text())
    ox = openstax_docs(a.openstax_raw, spec, a.download)
    for name, s in spec.items():
        aw.writerow([name, s["licence"], s["attribution"], "OpenStax", s["url"]])
    attrib.close()
    say("openstax modules", len(ox))
    rng = np.random.default_rng(SEED)
    fallback = len(texts["dev"]) < 20
    if fallback:  # too few first-build dev documents: hold out 1% (at least 20) of the focus training documents instead
        k = max(20, len(texts["train"]) // 100)
        hold = sorted(texts["train"], key=lambda x: hashlib.sha256(("focus-heldout|" + x[2]).encode()).digest())[:k]
        keys = {x[2] for x in hold}
        texts["train"] = [x for x in texts["train"] if x[2] not in keys]
        texts["dev"] += hold
    st["heldout-focus:documents"] = len(texts["dev"])
    st["heldout-focus:fallback-from-train"] = int(fallback)
    train = [(s_, t) for s_, t, _ in texts["train"]] + [("openstax", d["text"]) for d in ox] * OPENSTAX_REPEAT
    order = rng.permutation(len(train))

    # 2. tokenise and pack
    def pack_texts(name, items):
        arrs = list(tokenise_docs(tok, [t for _, t in items]))
        total = sum(len(x) for x in arrs)
        info = B.pack_stream(out, name, arrs, total)
        info["documents"] = len(arrs)
        info["by_source_tokens"] = dict(Counter({s: 0 for s, _ in items}))
        for (s, _), x in zip(items, arrs):
            info["by_source_tokens"][s] += int(len(x))
        return info

    assert seq == B.SEQ, (seq, B.SEQ)
    packed = {"cpt.train": pack_texts("cpt.train", [train[i] for i in order])}
    say("packed cpt.train", packed["cpt.train"])
    dev = [(s_, t) for s_, t, _ in texts["dev"]]
    packed["heldout.dev.focus"] = pack_texts("heldout.dev.focus", dev)
    n_dev = packed["heldout.dev.focus"]["rows"]
    if n_dev > 64:  # keep 64 rows, as for the other held-out sources
        BC.copy_rows(out, out, "heldout.dev.focus", "heldout.dev.focus.tmp", list(range(64)))
        for suf in ("tokens", "seg"):
            os.replace(out / f"heldout.dev.focus.tmp.{suf}.npy", out / f"heldout.dev.focus.{suf}.npy")
        packed["heldout.dev.focus"]["rows"] = 64

    # 3. replay rows, held-out prose and dialogue dev from the first build (unchanged)
    n_pre = base_man["packed"]["pretrain.train"]["rows"]
    rows = sorted(rng.choice(n_pre, size=min(a.replay_rows, n_pre), replace=False).tolist())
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

    # 4. samples for a human look, summary, manifest, checksums
    with open(out / "samples.jsonl", "w", encoding="utf-8") as f:
        for i in order[:60]:
            s, t = train[i]
            f.write(json.dumps({"source": s, "grade": round(reading_grade(t), 1), "topic_per_1000": round(topic_density(t), 1),
                                "text": t[:1500]}, ensure_ascii=False) + "\n")
    summary = {"seed": SEED, "seq": seq, "rule": RULE, "caps_tokens": CAPS, "openstax_repeat": OPENSTAX_REPEAT,
               "sources": {**{src: {"upstream": ds, "revision": first["sources"][ds]["revision"],
                                    "licence": "per-document (first build's admission: CC BY, CC0 or public domain)"}
                              for src, ds in UPSTREAM.items()},
                           **{k: {"revision": v["revision"], "licence": v["licence"], "evidence": v["licence_evidence"],
                                  "attribution": v["attribution"]} for k, v in spec.items()}},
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
