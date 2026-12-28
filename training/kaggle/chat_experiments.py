"""Boop 2 round two: run a list of fine-tuning experiments and their development evaluation in one
Kaggle T4 x2 session.

    python training/kaggle/chat_experiments.py --plan training/kaggle/plans/<name>.json \\
        --data <boop2-chat-data dir> --out /kaggle/working

A plan is JSON: {"decode_only": [{"name": ..., "file": ... (optional), "baselines": "<boop-1.7.pt glob>" (optional),
                                   "decodings": [...]}],
                 "runs": [{"id": "c1", "model": "boop-2-chat-c1", "init": "<portable weights glob>", "max_hours": 1.0,
                           "data": "<manifest.json glob>" (optional), "eval": false (optional),
                           "system_prompt": "v2" (optional, default the plan's or v1: must match the data build),
                           "eval_snapshots": false (optional: evaluate the end weights only)}],
                 "soups": [{"id": ..., "files": ["<weights glob>", ...], "system_prompt": "v1"}] (optional: weight
                           averages of finished runs, each evaluated like a run),
                 "reference": "<weights glob>" (optional: fixed model scoring every reply),
                 "decodings": [...], "eval_flags": ["--trim-pad", "--distortion"] (optional)}
For each run: torchrun training/gpu/train.py (fresh start from the given portable weights), then
eval2 --mode dev2 on that run's end-of-phase weights and best-by-dialogue-loss snapshot. A run's
training checkpoints (optimiser state) are deleted once its weights and evaluation are written, to
stay inside Kaggle's output limit; weights, snapshots, logs and reports are kept. A run that fails
is recorded and the next one starts. Nothing here pushes or publishes anything.
"""

import argparse
import glob
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TORCHRUN = [sys.executable, "-m", "torch.distributed.run", "--standalone", "--nproc_per_node", "2"]


def log(*a):
    print(f"[{time.strftime('%H:%M:%S')}]", *a, flush=True)


def run(cmd, timeout=None):
    log("$", " ".join(cmd))
    t0 = time.time()
    try:
        rc = subprocess.run(cmd, timeout=timeout).returncode
    except subprocess.TimeoutExpired:
        rc = "timeout"
    log("exit", rc, f"after {time.time() - t0:.0f} s")
    return rc


def one(pattern):
    hits = sorted(glob.glob(pattern, recursive=True))
    if len(hits) != 1:
        raise SystemExit(f"expected exactly one file for {pattern}, found {hits}")
    return hits[0]


EVAL_FLAGS = {"--trim-pad", "--distortion"}


def evaluate(a, name, files, decodings, flags=(), extra=()):
    out = Path(a.out) / "evals"
    out.mkdir(parents=True, exist_ok=True)
    bad = set(flags) - EVAL_FLAGS
    if bad:
        raise SystemExit(f"unknown eval flags {sorted(bad)}")
    return run(TORCHRUN + [str(ROOT / "evaluations/boop-2/eval2.py"), "--backend", "gpu", "--mode", "dev2", "--data", a.data,
                           "--out", str(out), "--report-name", f"dev2_{name}.json", "--weights-glob", ",".join(files),
                           "--decodings", json.dumps(decodings)] + list(flags) + list(extra))


def eval_extra(plan):
    """--reference-weights from the plan's 'reference' glob (a file)."""
    ex = []
    if plan.get("reference"):
        ex += ["--reference-weights", one(plan["reference"])]
    return ex


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    plan = json.loads((ROOT / a.plan).read_text() if not Path(a.plan).is_absolute() else Path(a.plan).read_text())
    status = {"plan": a.plan, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "items": []}
    sfile = Path(a.out) / "experiments.json"

    def note(item):
        status["items"].append(item)
        sfile.write_text(json.dumps(status, indent=1))

    flags, extra = plan.get("eval_flags", ()), eval_extra(plan)
    for d in plan.get("decode_only", []):
        files = [one(d["file"])] if d.get("file") else []
        ex = extra + (["--baselines", str(Path(one(d["baselines"])).parent)] if d.get("baselines") else [])
        rc = evaluate(a, d["name"], files, d.get("decodings") or plan["decodings"], flags, ex)
        note({"decode_only": d["name"], "rc": rc})
    for r in plan.get("runs", []):
        rd = Path(a.out) / "runs" / r["id"]
        hits = sorted(glob.glob(r["init"], recursive=True))
        if len(hits) != 1:
            log("skipping", r["id"], "- initial weights", r["init"], "found", hits)
            note({"run": r["id"], "skipped": f"initial weights not found exactly once: {hits}"})
            continue
        init = hits[0]
        data = str(Path(one(r["data"])).parent) if r.get("data") else a.data
        cmd = TORCHRUN + [str(ROOT / "training/gpu/train.py"), "--model", r["model"], "--hardware", "t4x2", "--data", data,
                          "--out", str(rd), "--start", "fresh", "--init-weights", init, "--skip-device-check",
                          "--exec", "compiled", "--verify-data", "quick", "--eval-every", str(r.get("eval_every", 25)),
                          "--log-every", "10"]
        # max_hours is training time: the trainer's deadline subtracts the hardware's safety margin
        # (meant for 12-hour sessions), so that margin is added here.
        margin_h = json.loads((ROOT / "configs/gpu/t4x2.json").read_text())["session"]["safety_margin_minutes"] / 60
        hours = r.get("max_hours", 1.0) + margin_h
        cmd += ["--max-hours", f"{hours:.3f}"]
        rc = run(cmd, timeout=int(3600 * (hours + 0.25)))
        rep = rd / "gpu_report.json"
        rj = json.loads(rep.read_text()) if rep.exists() else {}
        item = {"run": r["id"], "model": r["model"], "init": init, "data": data, "train_rc": rc,
                "finished": bool(rj.get("finished")), "stopped_because": rj.get("stopped_because")}
        files = sorted(glob.glob(str(rd / "weights" / "*-end.pt")))
        if r.get("eval_snapshots", plan.get("eval_snapshots", True)):
            files += sorted(glob.glob(str(rd / "snapshots" / "best-*.pt")))
        sp = r.get("system_prompt", plan.get("system_prompt", "v1"))
        item["system_prompt"] = sp
        if files and r.get("eval", True):
            item["eval_rc"] = evaluate(a, r["id"], files, r.get("decodings") or plan["decodings"], flags,
                                       extra + ["--system-prompt", sp])
        if (rd / "checkpoints").exists() and files and item["finished"] and not r.get("keep_checkpoints"):
            shutil.rmtree(rd / "checkpoints")
            item["checkpoints"] = "deleted after weights and evaluation were written"
        note(item)
    for sp in plan.get("soups", []):
        # Uniform weight average of finished runs (same recipe and start, different data order), then evaluated.
        ins = [one(g) for g in sp["files"]]
        out = Path(a.out) / "soups" / sp["id"] / "weights" / f"{sp['id']}-soup-end.pt"
        out.parent.mkdir(parents=True, exist_ok=True)
        rc = run([sys.executable, "-m", "training.common.weights", "soup", str(out), *ins, "--name", sp["id"]])
        item = {"soup": sp["id"], "inputs": ins, "rc": rc}
        if rc == 0:
            prompt = sp.get("system_prompt", plan.get("system_prompt", "v1"))
            item["system_prompt"] = prompt
            item["eval_rc"] = evaluate(a, sp["id"], [str(out)], sp.get("decodings") or plan["decodings"], flags,
                                       extra + ["--system-prompt", prompt])
        note(item)
    log("all done")


if __name__ == "__main__":
    main()
