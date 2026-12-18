"""Pre-flight checks run by every trainer before the first update, on rank 0 (results broadcast).

Each check returns (ok, detail). A failed check stops the run before any weight is touched:

    config      the model and hardware configs are consistent (config.validate)
    data        manifest, tokeniser and SHA256SUMS match the config; array files match their checksums
    tokeniser   the data's tokeniser has the model's vocabulary, the config's SHA-256 and the specials
    memory      enough free host RAM and accelerator memory for the configured run
    start       fresh vs resume: a fresh start refuses to run where compatible checkpoints exist (it
                would duplicate or overwrite a run); a resume refuses when there is nothing to resume
                or the newest checkpoint already finished every phase
    output      the output folder is not held by another live run (lock file with pid and host)
"""

import json
import os
import socket
import time
from pathlib import Path

from training.common import checkpoint as ckpt
from training.common.checkpoint import sha256_file

SPECIALS = ["<|pad|>", "<|endoftext|>", "<|system|>", "<|user|>", "<|assistant|>", "<|end|>"]


def fingerprints(plan, data_dir):
    man = json.loads((Path(data_dir) / "manifest.json").read_text())
    return {"recipe_sha256": plan["recipe_sha256"], "tokenizer_sha256": man["tokenizer"]["sha256"],
            "data_sha256": sha256_file(Path(data_dir) / "SHA256SUMS.txt"), "model": plan["name"],
            "code_sha256": os.environ.get("BOOP_CODE_SHA256") or os.environ.get("BOOP2_CODE_SHA256")}


def check_data(plan, data_dir, verify="full"):
    d = Path(data_dir)
    man_p, sums_p = d / "manifest.json", d / "SHA256SUMS.txt"
    if not man_p.exists() or not sums_p.exists():
        return False, f"{d} lacks manifest.json or SHA256SUMS.txt"
    sums_sha = sha256_file(sums_p)
    want = plan["data"].get("sha256sums_sha256")
    if want and sums_sha != want:
        return False, f"SHA256SUMS.txt is {sums_sha[:12]}…, the config expects {want[:12]}… (different data build)"
    sums = dict(reversed(line.split()) for line in sums_p.read_text().splitlines() if line.strip())
    if sums.get("manifest.json") != sha256_file(man_p):
        return False, "manifest.json does not match SHA256SUMS.txt"
    names = set()
    for arr in plan["data"]["train_arrays"] + [n for n in json.loads(man_p.read_text())["packed"] if n.endswith((".dev",)) or ".dev." in n]:
        for suffix in ("tokens.npy", "seg.npy", "mask.npy"):
            f = f"{arr}.{suffix}"
            if f in sums:
                names.add(f)
    missing = [n for n in sorted(names) if not (d / n).exists()]
    if missing:
        return False, f"missing data files: {missing[:5]}"
    checked = []
    if verify == "full":
        bad = [n for n in sorted(names) if sha256_file(d / n) != sums[n]]
        if bad:
            return False, f"checksum mismatch: {bad[:5]}"
        checked = sorted(names)
    return True, {"sha256sums": sums_sha, "files_hashed": len(checked), "files_present": len(names), "verify": verify}


def check_tokeniser(plan, data_dir):
    man = json.loads((Path(data_dir) / "manifest.json").read_text())
    t = man["tokenizer"]
    problems = []
    if t["vocab_size"] != plan["model"]["vocab"]:
        problems.append(f"data tokeniser has {t['vocab_size']} entries, the model {plan['model']['vocab']}")
    if plan["tokenizer"].get("sha256") and t["sha256"] != plan["tokenizer"]["sha256"]:
        problems.append("data tokeniser SHA-256 differs from the config")
    if t.get("specials") and t["specials"][:len(SPECIALS)] != SPECIALS:
        problems.append(f"special tokens differ: {t['specials']}")
    if not man.get("round_trip_ok", False):
        problems.append("the data build's tokeniser round-trip check did not pass")
    return (not problems), (problems or {"sha256": t["sha256"], "vocab": t["vocab_size"]})


def host_available_bytes():
    """Memory the kernel can hand out now: MemAvailable, which counts reclaimable page cache (memory-mapped
    training arrays from an earlier run fill the cache and would otherwise look 'used'), else free pages."""
    try:
        for line in open("/proc/meminfo"):
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    except OSError:
        pass
    try:
        return os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    except (ValueError, OSError, AttributeError):
        return None


def check_memory(plan, x):
    h = plan["hardware"]
    out = {}
    avail = host_available_bytes()
    if avail is not None:
        out["host_available_bytes"] = avail
    need_host = h.get("min_host_ram_bytes")
    if avail is not None and need_host and avail < need_host:
        return False, f"only {avail / 1e9:.1f} GB host RAM free, {need_host / 1e9:.1f} GB wanted"
    mem = x.memory() if x is not None else {}
    out["device"] = mem
    need_dev = h.get("min_free_gpu_bytes")
    if need_dev and mem.get("total_bytes") and mem.get("used_bytes") is not None:
        free = mem["total_bytes"] - mem["used_bytes"]
        if free < need_dev:
            return False, f"only {free / 1e9:.1f} GB free on the accelerator, {need_dev / 1e9:.1f} GB wanted"
    return True, out


def check_start(start, fp, search_dirs, allow_fresh_over_checkpoints=False, n_phases=None):
    found = [m for m in ckpt.candidates(search_dirs) if ckpt.compatible(m, fp)]
    newest = found[0] if found else None
    if start == "fresh":
        if found and not allow_fresh_over_checkpoints:
            return False, (f"fresh start refused: {len(found)} compatible checkpoint(s) exist, newest {newest['file']} "
                           f"at {newest['progress'].get('phase')} update {newest['progress'].get('update')}. Resume it, "
                           "or detach those inputs, or pass --allow-fresh-over-checkpoints deliberately")
        return True, {"start": "fresh", "compatible_checkpoints_ignored": len(found)}
    if start == "resume":
        if not found:
            return False, "resume refused: no compatible checkpoint in the output folder or attached inputs"
        if newest["progress"].get("finished") or (n_phases is not None and newest["progress"].get("phase_index", 0) >= n_phases):
            return False, f"resume refused: {newest['file']} already finished every phase"
        return True, {"start": "resume", "newest": newest["file"], "progress": {k: newest["progress"].get(k) for k in ("phase", "update")}}
    return False, f"unknown start mode {start!r}: choose 'fresh' or 'resume'"


class OutputLock:
    """One live run per output folder. A stale lock (dead pid on this host) is replaced."""

    def __init__(self, out):
        self.p = Path(out) / "RUN.lock"

    def acquire(self):
        if self.p.exists():
            try:
                old = json.loads(self.p.read_text())
            except ValueError:
                old = {}
            alive = old.get("host") == socket.gethostname() and _pid_alive(old.get("pid"))
            if alive:
                return False, f"output folder is in use by pid {old.get('pid')} since {old.get('since')}"
        self.p.parent.mkdir(parents=True, exist_ok=True)
        self.p.write_text(json.dumps({"pid": os.getpid(), "host": socket.gethostname(),
                                      "since": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}))
        return True, str(self.p)

    def release(self):
        try:
            self.p.unlink()
        except FileNotFoundError:
            pass


def _pid_alive(pid):
    if not pid:
        return False
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, ValueError):
        return False


def preflight(plan, args, x, search_dirs):
    """All checks; returns a report dict and raises SystemExit naming every failure."""
    from training.common import config as C
    rep, fails = {}, []

    def run(name, fn, *a, **k):
        try:
            ok, detail = fn(*a, **k)
        except Exception as e:  # noqa: BLE001
            ok, detail = False, f"{type(e).__name__}: {e}"
        rep[name] = {"ok": ok, "detail": detail}
        if not ok:
            fails.append(f"{name}: {detail}")

    run("config", lambda: (True, C.validate(plan) and {"recipe_sha256": plan["recipe_sha256"]}))
    run("data", check_data, plan, args.data, args.verify_data)
    run("tokeniser", check_tokeniser, plan, args.data)
    run("memory", check_memory, plan, x)
    if not fails:
        fp = fingerprints(plan, args.data)
        rep["fingerprints"] = fp
        run("start", check_start, args.start, fp, search_dirs, args.allow_fresh_over_checkpoints, len(plan["phases"]))
    if fails:
        raise SystemExit("pre-flight failed: " + " | ".join(fails))
    return rep
