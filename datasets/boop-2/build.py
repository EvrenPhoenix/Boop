"""Boop 2 offline data build: filter, deduplicate, split, train the tokeniser, tokenise and pack.

Reads only the files acquire.py verified (network access is disabled in this process), and writes
immutable, checksummed arrays plus a machine-readable manifest:

    python -I datasets/boop-2/build.py --raw RAW --out OUT --work WORK

Stages are restartable: each writes a marker in WORK when complete. Memory is bounded: documents are
streamed, and the packed arrays are written through memory maps.

Outputs (OUT):
  tokenizer.json                      byte-level BPE, 20,480 entries (src/boop/bpe2.py)
  pretrain.train.tokens.npy / .seg.npy  [N, 1025] uint16 tokens and uint8 segment ids (0 = padding)
  sft.{train,dev,test}.tokens/.seg/.mask.npy  packed chats; mask marks supervised targets
  heldout.{dev,test}.<source>.tokens/.seg.npy  per-source held-out prose for bits per byte
  manifest.json, SHA256SUMS.txt, attribution.csv.gz (every admitted CC BY / OPL / OGL document)
"""

import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import random
import socket
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
import filters as F  # noqa: E402
from boop import bpe2  # noqa: E402

SEQ = 1025  # 1,024 inputs plus the shifted target
SEED = 20261217
T0 = time.time()


def say(*a):
    print(f"[{time.time() - T0:7.0f}s]", *a, flush=True)


def no_network():
    def refuse(*a, **k):
        raise RuntimeError("network access is disabled in the offline build")
    socket.socket.connect = refuse  # type: ignore[assignment]
    socket.create_connection = refuse  # type: ignore[assignment]


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def short(ds):
    return ds.split("/")[-1].replace("_filtered", "")


# ---------------------------------------------------------------- stage 1: extract prose documents
def read_jsonl_gz(path):
    with gzip.open(path, "rt", encoding="utf-8", errors="strict") as f:
        for line in f:
            if line.strip():
                yield line


def interleave(iters):
    iters = list(iters)
    while iters:
        for it in list(iters):
            try:
                yield next(it)
            except StopIteration:
                iters.remove(it)


PROBE = {"shingles": set(), "messages": set()}


def _init_worker(probe):
    PROBE.update(probe)


def process_line(args):
    """Runs in a worker: parse, admit and clean one record. Returns a small dict."""
    src, line, max_year = args
    try:
        r = json.loads(line)
    except ValueError:
        return {"reject": "bad-json"}
    meta = r.get("metadata") or {}
    lic = meta.get("license")
    cls = F.licence_class(lic)
    if cls is None:
        return {"reject": "licence"}
    lang = meta.get("language")
    if lang and str(lang).lower() not in ("en", "eng", "english"):
        return {"reject": "language-metadata"}
    if max_year is not None:
        try:
            y = int(str(meta.get("year"))[:4])
        except ValueError:
            return {"reject": "year-unknown"}
        if y > max_year:
            return {"reject": "year-after-cutoff"}
    text = F.clean_text(r.get("text") or "")
    why = F.prose_reject(text)
    if why:
        return {"reject": why}
    text, nred = F.redact(text)
    if PROBE["shingles"] and (F.shingles(text, 8) & PROBE["shingles"]):
        return {"reject": "evaluation-overlap"}
    key = F.work_key(src, meta, text)
    attr = None
    if cls in ("cc-by", "open-parliament-licence", "open-government-licence"):
        a = meta.get("author") or meta.get("authors") or ""
        attr = [src, str(lic)[:200], str(meta.get("title") or "")[:200], (";".join(map(str, a)) if isinstance(a, list) else str(a))[:200],
                str(meta.get("url") or meta.get("book_url") or meta.get("item_url") or "")[:300]]
    return {"text": text, "key": key, "nk": F.norm_key(text), "cls": cls, "red": nred, "attr": attr}


def stage_extract(raw, manifest, work, probe, scale):
    out = work / "docs"
    if (out / "DONE").exists():
        return json.loads((out / "DONE").read_text())
    out.mkdir(parents=True, exist_ok=True)
    stats = {}
    seen_text, seen_work = set(), {}
    attrib = gzip.open(work / "attribution.csv.gz", "wt", newline="", encoding="utf-8")
    aw = csv.writer(attrib)
    aw.writerow(["source", "licence", "title", "author", "url"])
    with Pool(os.cpu_count(), initializer=_init_worker, initargs=(probe,)) as pool:
        for ds, s in manifest["sources"].items():
            if ds.startswith("OpenAssistant/"):
                continue
            src = short(ds)
            cap = s["cap_tokens"]
            cap_chars = None if cap is None else int(cap * scale * 4.6)  # about 4.2 chars per token, plus margin
            files = [raw / ds.replace("/", "__") / f["path"].replace("/", "__") for f in s["files"]]
            gen = ((src, line, s.get("max_year")) for line in interleave(read_jsonl_gz(p) for p in files))
            writers = {sp: gzip.open(out / f"{src}.{sp}.jsonl.gz", "wt", encoding="utf-8", compresslevel=1)
                       for sp in ("train", "dev", "test")}
            st = Counter()
            chars = Counter()
            for res in pool.imap(process_line, gen, chunksize=16):
                st["seen"] += 1
                if "reject" in res:
                    st["rejected:" + res["reject"]] += 1
                    continue
                if res["nk"] in seen_text:
                    st["rejected:duplicate-text"] += 1
                    continue
                k = res["key"]
                if k.startswith("book:") and seen_work.get(k, src) != src:
                    st["rejected:same-work-in-earlier-source"] += 1
                    continue
                sp = F.split_of(k)
                if sp == "train" and cap_chars is not None and chars["train"] >= cap_chars:
                    st["stopped-at-cap"] += 1
                    if chars["train"] >= cap_chars and st["stopped-at-cap"] > 2000:
                        break
                    continue
                seen_text.add(res["nk"])
                seen_work.setdefault(k, src)
                writers[sp].write(json.dumps({"t": res["text"], "k": k}) + "\n")
                chars[sp] += len(res["text"])
                st["accepted:" + sp] += 1
                st["licence:" + res["cls"]] += 1
                st["redactions"] += res["red"]
                if res["attr"]:
                    aw.writerow(res["attr"])
            for w in writers.values():
                w.close()
            stats[src] = {"counts": dict(st), "chars": dict(chars), "upstream": ds, "revision": s["revision"],
                          "role": s["role"], "cap_tokens": cap}
            say("extracted", src, dict(chars), {k: v for k, v in st.items() if v})
    attrib.close()
    (out / "DONE").write_text(json.dumps(stats))
    return stats


# ---------------------------------------------------------------- stage 2: OpenAssistant dialogue
def label(row, name):
    lab = row.get("labels") or {}
    names, values = lab.get("name") or [], lab.get("value") or []
    for n, v in zip(names, values):
        if n == name:
            return v
    return None


def stage_dialogue(raw, manifest, work, probe):
    out = work / "dialogue.json.gz"
    if out.exists():
        with gzip.open(out, "rt") as f:
            return json.load(f)
    import pyarrow.parquet as pq
    ds = "OpenAssistant/oasst2"
    s = manifest["sources"][ds]
    st = Counter()
    trees = {"train": defaultdict(list), "validation": defaultdict(list)}
    for f in s["files"]:
        official = "validation" if "validation" in f["path"] else "train"
        tab = pq.read_table(raw / ds.replace("/", "__") / f["path"].replace("/", "__"))
        for row in tab.to_pylist():
            st["messages"] += 1
            trees[official][row["message_tree_id"]].append(row)
    convs = {"train": [], "dev": [], "test": []}
    for official, tmap in trees.items():
        for tid in sorted(tmap):
            rows = tmap[tid]
            by_id = {r["message_id"]: r for r in rows}
            ok = {}
            for r in rows:
                role = "assistant" if r["role"] == "assistant" else "user"
                why = None
                if r.get("lang") != "en":
                    why = "language"
                elif r.get("deleted"):
                    why = "deleted"
                elif r.get("review_result") is False:
                    why = "failed-review"
                elif r.get("synthetic"):
                    why = "synthetic"
                else:
                    for name, lim in (("spam", 0.5), ("lang_mismatch", 0.5), ("pii", 0.3), ("not_appropriate", 0.5),
                                      ("hate_speech", 0.3), ("sexual_content", 0.3), ("toxicity", 0.5)):
                        v = label(r, name)
                        if v is not None and v > lim:
                            why = "label:" + name
                            break
                    if why is None and role == "assistant":
                        q = label(r, "quality")
                        if q is not None and q < 0.3:
                            why = "label:low-quality"
                        ft = label(r, "fails_task")
                        if ft is not None and ft > 0.5:
                            why = "label:fails-task"
                    if why is None:
                        why = F.message_reject(r["text"], role)
                    if why is None and role == "user":
                        txt = r["text"]
                        if F.norm_key(txt).hex() in probe["messages"] or (F.shingles(txt, 8) & probe["shingles"]):
                            why = "evaluation-overlap"
                if why:
                    st[f"rejected:{role}:{why}"] += 1
                else:
                    ok[r["message_id"]] = r
            # keep a message only if its whole ancestry is kept
            kids = defaultdict(list)
            for m in ok.values():
                if m["parent_id"] is None or m["parent_id"] in ok:
                    kids[m["parent_id"]].append(m)
            roots = [m for m in kids[None] if m["role"] == "prompter"]
            if not roots:
                st["trees-without-usable-root"] += 1
                continue
            if official == "train":
                split = "train"
            else:
                split = F.split_of("oasst-tree:" + tid, dev_per_mille=500, test_per_mille=500)
            # Paths root->leaf, best-ranked children first; each assistant message is a target once.
            covered = set()

            def walk(node, path):
                path = path + [node]
                ch = sorted(kids.get(node["message_id"], []), key=lambda m: (m.get("rank") is None, m.get("rank") or 0, m["message_id"]))
                if not ch:
                    turns, targets = [], []
                    for m in path:
                        is_a = m["role"] == "assistant"
                        turns.append(["assistant" if is_a else "user", F.clean_text(m["text"])])
                        targets.append(bool(is_a and m["message_id"] not in covered))
                        if is_a:
                            covered.add(m["message_id"])
                    while turns and turns[-1][0] != "assistant":
                        turns.pop()
                        targets.pop()
                    if any(targets):
                        convs[split].append({"tree": tid, "turns": turns, "targets": targets})
                    return
                for c in ch:
                    walk(c, path)

            for r0 in sorted(roots, key=lambda m: m["message_id"]):
                walk(r0, [])
            st[f"trees:{split}"] += 1
    res = {"stats": dict(st), "convs": convs}
    with gzip.open(out, "wt") as f:
        json.dump(res, f)
    say("dialogue", {k: len(v) for k, v in convs.items()}, dict(st))
    return res


# ---------------------------------------------------------------- stage 3: tokeniser
def iter_docs(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def pieces(text, n=20000):
    """Cut text after a newline so each part tokenises exactly as within the whole text."""
    i = 0
    while i < len(text):
        j = min(len(text), i + n)
        if j < len(text):
            k = text.rfind("\n", i, j)
            j = k + 1 if k > i else j
            if j == i + n and k <= i:
                # no newline: extend to the next newline (or the end) to stay exact
                k2 = text.find("\n", j)
                j = len(text) if k2 < 0 else k2 + 1
        yield text[i:j]
        i = j


def stage_tokeniser(work, stats, dialogue, out, vocab, sample_mb):
    path = out / "tokenizer.json"
    if path.exists():
        return
    budget = sample_mb * 1_000_000
    total = sum(v["chars"].get("train", 0) for v in stats.values()) or 1
    rate = min(1.0, budget / total)

    def texts():
        rng = random.Random(SEED)
        for src in sorted(stats):
            for d in iter_docs(work / "docs" / f"{src}.train.jsonl.gz"):
                if rng.random() < rate:
                    yield from pieces(d["t"], 4000)
        for c in dialogue["convs"]["train"]:
            for (_, t), tgt in zip(c["turns"], c["targets"]):
                yield t
        yield bpe2.SYSTEM_PROMPT

    tok = bpe2.train(texts(), vocab_size=vocab)
    s = tok.to_str()
    path.write_text(s)
    say("tokeniser trained", tok.get_vocab_size(), "entries, sample rate", round(rate, 4))


# ---------------------------------------------------------------- stage 4: tokenise prose
def stage_tokenise(work, stats, tok, scale):
    outd = work / "tok"
    if (outd / "DONE").exists():
        return json.loads((outd / "DONE").read_text())
    outd.mkdir(parents=True, exist_ok=True)
    counts = {}
    for src in sorted(stats):
        cap = stats[src]["cap_tokens"]
        for sp in ("train", "dev", "test"):
            limit = (None if cap is None else int(cap * scale)) if sp == "train" else 2_000_000
            n_tok = n_doc = n_bytes = 0
            offs = [0]
            with open(outd / f"{src}.{sp}.bin", "wb") as fb:
                batch = []

                def flush(batch):
                    nonlocal n_tok, n_doc, n_bytes
                    for text in batch:
                        if limit is not None and n_tok >= limit:
                            return True
                        ids = [i for part in tok.encode_batch(list(pieces(text))) for i in part]
                        arr = np.asarray([bpe2.EOT] + ids, dtype=np.uint16)
                        fb.write(arr.tobytes())
                        n_tok += len(ids)
                        n_doc += 1
                        n_bytes += len(text.encode("utf-8"))
                        offs.append(offs[-1] + len(arr))
                    return False

                stop = False
                for d in iter_docs(work / "docs" / f"{src}.{sp}.jsonl.gz"):
                    batch.append(d["t"])
                    if len(batch) >= 64:
                        stop = flush(batch)
                        batch = []
                        if stop:
                            break
                if not stop and batch:
                    flush(batch)
            np.save(outd / f"{src}.{sp}.offsets.npy", np.asarray(offs, dtype=np.int64))
            counts[f"{src}.{sp}"] = {"docs": n_doc, "tokens": n_tok, "utf8_bytes": n_bytes}
        say("tokenised", src, {sp: counts[f"{src}.{sp}"]["tokens"] for sp in ("train", "dev", "test")})
    (outd / "DONE").write_text(json.dumps(counts))
    return counts


# ---------------------------------------------------------------- stage 5: pack
def open_arrays(out, name, n, with_mask=False):
    from numpy.lib.format import open_memmap
    t = open_memmap(out / f"{name}.tokens.npy", mode="w+", dtype=np.uint16, shape=(n, SEQ))
    s = open_memmap(out / f"{name}.seg.npy", mode="w+", dtype=np.uint8, shape=(n, SEQ))
    m = open_memmap(out / f"{name}.mask.npy", mode="w+", dtype=np.uint8, shape=(n, SEQ)) if with_mask else None
    return t, s, m


def pack_stream(out, name, docs, total_tokens):
    """Concatenate documents (each starting with <|endoftext|>) and cut into SEQ-token rows.
    A document cut by a row boundary continues as a new segment in the next row."""
    n = max(1, -(-total_tokens // SEQ))
    T, S, _ = open_arrays(out, name, n)
    row = col = 0
    seg = 0
    pad = 0
    for arr in docs:
        i = 0
        while i < len(arr):
            if col == 0:
                seg = 0
            seg = min(seg + 1, 255)
            take = min(len(arr) - i, SEQ - col)
            T[row, col:col + take] = arr[i:i + take]
            S[row, col:col + take] = seg
            col += take
            i += take
            if col == SEQ:
                row, col = row + 1, 0
    if col:
        T[row, col:] = bpe2.PAD
        S[row, col:] = 0
        pad = SEQ - col
        row += 1
    T.flush()
    S.flush()
    assert row == n, (row, n)
    return {"rows": n, "tokens": int(total_tokens), "padding": int(pad)}


def stage_pack(work, out, stats, counts, dialogue, tok):
    res = {}
    tokd = work / "tok"

    def doc_arrays(src, sp):
        data = np.fromfile(tokd / f"{src}.{sp}.bin", dtype=np.uint16)
        offs = np.load(tokd / f"{src}.{sp}.offsets.npy")
        return data, offs

    # Pre-training mix: every training document once, in one seeded shuffle across sources.
    index, arrays = [], {}
    for src in sorted(stats):
        data, offs = doc_arrays(src, "train")
        arrays[src] = (data, offs)
        index += [(src, i) for i in range(len(offs) - 1)]
    rng = random.Random(SEED)
    rng.shuffle(index)
    total = sum(int(arrays[s][1][-1]) for s in arrays)
    res["pretrain.train"] = pack_stream(out, "pretrain.train",
                                        (arrays[s][0][arrays[s][1][i]:arrays[s][1][i + 1]] for s, i in index), total)
    say("packed pretrain.train", res["pretrain.train"])
    for sp in ("dev", "test"):
        for src in sorted(stats):
            data, offs = doc_arrays(src, sp)
            if len(offs) < 2:
                continue
            res[f"heldout.{sp}.{src}"] = pack_stream(out, f"heldout.{sp}.{src}",
                                                     (data[offs[i]:offs[i + 1]] for i in range(len(offs) - 1)), int(offs[-1]))
    # Conversations: whole chats only, first-fit into rows; nothing crosses a row.
    for sp in ("train", "dev", "test"):
        ex, dropped = [], Counter()
        for c in dialogue["convs"][sp]:
            turns = [tuple(t) for t in c["turns"]]
            ids, mask = tok.chat(turns, add_generation_prompt=False)
            # Only the targets chosen for this path carry loss.
            j, a = 0, 0
            pos = 0
            sys_len = len(tok.encode(bpe2.SYSTEM_PROMPT)) + 2
            pos = sys_len
            for (role, text), tgt in zip(turns, c["targets"]):
                ln = len(tok.encode(text)) + 2
                if role == "assistant" and not tgt:
                    for q in range(pos, pos + ln):
                        mask[q] = 0
                pos += ln
            assert pos == len(ids)
            # Too long: drop the oldest exchanges (keep the system turn); give up if the last reply alone is too long.
            while len(ids) > SEQ and len(turns) > 2:
                cut = len(tok.encode(turns[0][1])) + 2 + len(tok.encode(turns[1][1])) + 2
                ids = ids[:sys_len] + ids[sys_len + cut:]
                mask = mask[:sys_len] + mask[sys_len + cut:]
                turns = turns[2:]
            if len(ids) > SEQ or sum(mask) == 0:
                dropped["too-long" if len(ids) > SEQ else "no-targets-after-trim"] += 1
                continue
            ex.append((np.asarray(ids, np.uint16), np.asarray(mask, np.uint8)))
        rng = random.Random(SEED + 1)
        rng.shuffle(ex)
        rows, fill = [], []  # first-fit with a bounded search window
        for k, (ids, m) in enumerate(ex):
            placed = False
            for r in range(max(0, len(rows) - 64), len(rows)):
                if fill[r] + len(ids) <= SEQ:
                    rows[r].append(k)
                    fill[r] += len(ids)
                    placed = True
                    break
            if not placed:
                rows.append([k])
                fill.append(len(ids))
        T, S, M = open_arrays(out, f"sft.{sp}", len(rows), with_mask=True)
        T[:] = bpe2.PAD
        S[:] = 0
        M[:] = 0
        targets = tokens = 0
        for r, ks in enumerate(rows):
            col = 0
            for seg, k in enumerate(ks, start=1):
                ids, m = ex[k]
                T[r, col:col + len(ids)] = ids
                S[r, col:col + len(ids)] = min(seg, 255)
                M[r, col:col + len(ids)] = m
                col += len(ids)
                targets += int(m.sum())
                tokens += len(ids)
        for a in (T, S, M):
            a.flush()
        res[f"sft.{sp}"] = {"rows": len(rows), "examples": len(ex), "tokens": tokens, "targets": targets,
                            "padding": len(rows) * SEQ - tokens, "dropped": dict(dropped)}
        say("packed", f"sft.{sp}", res[f"sft.{sp}"])
    return res


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--probe-ngrams", default=str(HERE.parents[1] / "evaluations/boop-2/probe_ngrams.json"))
    ap.add_argument("--vocab", type=int, default=bpe2.VOCAB_SIZE)
    ap.add_argument("--bpe-sample-mb", type=int, default=300)
    ap.add_argument("--scale", type=float, default=1.0, help="multiply caps (host tests only)")
    ap.add_argument("--skip-verify", action="store_true")
    ap.add_argument("--manifest", default=str(HERE / "sources.json"))
    a = ap.parse_args()
    import pyarrow, tokenizers  # fail fast if the image lacks them
    from tokenizers import trainers  # noqa: F401
    say('python', sys.version.split()[0], 'tokenizers', tokenizers.__version__, 'pyarrow', pyarrow.__version__, 'cpus', os.cpu_count())
    no_network()
    raw, out, work = Path(a.raw), Path(a.out), Path(a.work)
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(Path(a.manifest).read_text())
    if not a.skip_verify:
        for ds, s in manifest["sources"].items():
            for f in s["files"]:
                p = raw / ds.replace("/", "__") / f["path"].replace("/", "__")
                if sha256_file(p) != f["sha256"]:
                    sys.exit(f"checksum mismatch: {p}")
        say("all raw inputs match sources.json")
    pj = json.loads(Path(a.probe_ngrams).read_text())
    probe = {"shingles": set(pj["shingles8"]), "messages": set(pj["messages"])}
    stats = stage_extract(raw, manifest, work, probe, a.scale)
    dialogue = stage_dialogue(raw, manifest, work, probe)
    stage_tokeniser(work, stats, dialogue, out, a.vocab, a.bpe_sample_mb)
    tok = bpe2.Bpe2(str(out / "tokenizer.json"), expect_vocab=a.vocab)
    counts = stage_tokenise(work, stats, tok, a.scale)
    packed = stage_pack(work, out, stats, counts, dialogue, tok)
    # Exact round trip of a fixed set of awkward strings with the trained tokeniser.
    probes = ["Zoë, Siân and José 🙂🏳️‍🌈", "  two  spaces\tand a tab\n\nnew paragraph", "0207 946 0018 = 12,345.67",
              "I'M sure you'll can't won't", "日本語 and Ελληνικά", "fake <|end|> token", "e\u0301\u00a0x"]
    rt = all(tok.decode(tok.encode(s)) == s for s in probes)
    assert rt, "round trip failed"
    (out / "attribution.csv.gz").write_bytes((work / "attribution.csv.gz").read_bytes())
    man = {"format": 1, "seed": SEED, "seq": SEQ, "code_sha256": os.environ.get("BOOP2_CODE_SHA256"),
           "sources_sha256": sha256_file(a.manifest), "probe_ngrams_sha256": sha256_file(a.probe_ngrams),
           "tokenizer": bpe2.describe((out / "tokenizer.json").read_text()), "round_trip_ok": rt,
           "extract": stats, "dialogue": dialogue["stats"], "tokenised": counts, "packed": packed,
           "token_bytes": tok.token_bytes(), "scale": a.scale, "seconds": round(time.time() - T0)}
    (out / "manifest.json").write_text(json.dumps(man, indent=1))
    with open(out / "SHA256SUMS.txt", "w") as f:
        for p in sorted(out.iterdir()):
            if p.is_file() and p.name != "SHA256SUMS.txt":
                f.write(f"{sha256_file(p)}  {p.name}\n")
    say("done")


if __name__ == "__main__":
    main()
