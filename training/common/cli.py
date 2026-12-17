"""Command-line options shared by the GPU and TPU trainers, and the common session driver."""

import argparse
import json
import sys
import time
import traceback
from pathlib import Path


def parser(hardware_default, description):
    ap = argparse.ArgumentParser(description=description)
    ap.add_argument("--model", default="boop-2", help="configs/models/<name>.json or a path")
    ap.add_argument("--hardware", default=hardware_default, help="configs/gpu|tpu/<name>.json or a path")
    ap.add_argument("--data", required=True, help="folder with manifest.json, SHA256SUMS.txt and the packed arrays")
    ap.add_argument("--out", required=True, help="output folder (checkpoints, logs, weights, report)")
    ap.add_argument("--start", choices=["fresh", "resume"], required=True,
                    help="explicit: 'fresh' builds new weights and refuses if compatible checkpoints exist; "
                         "'resume' continues the newest trusted compatible checkpoint and refuses if there is none")
    ap.add_argument("--preflight-only", action="store_true", help="run the checks (and the device checks) and stop: no training")
    ap.add_argument("--skip-device-check", action="store_true", help="resumed sessions: keep the hardware identity check, skip the slower numerical checks")
    ap.add_argument("--verify-data", choices=["full", "quick"], default="full", help="hash every training array (full) or only check presence (quick)")
    ap.add_argument("--max-hours", type=float, help="stop earlier than the hardware session cap")
    ap.add_argument("--max-updates", type=int, help="stop after this many updates in this session")
    ap.add_argument("--stop-after-phase", help="stop cleanly when this phase finishes (e.g. pretrain)")
    ap.add_argument("--init-weights", help="fresh start from a portable weights file (fresh optimiser)")
    ap.add_argument("--allow-fresh-over-checkpoints", action="store_true", help="deliberately start fresh beside compatible checkpoints")
    ap.add_argument("--resume-search", nargs="*", default=None, help="extra folders searched for checkpoints (default: /kaggle/input if present)")
    ap.add_argument("--log-every", type=int, default=50)
    ap.add_argument("--eval-every", type=int, default=1000)
    return ap


def finish_args(args):
    if args.resume_search is None:
        args.resume_search = ["/kaggle/input"] if Path("/kaggle/input").exists() else []
    if args.init_weights and args.start != "fresh":
        sys.exit("--init-weights only makes sense with --start fresh")
    return args


def run_session(x, args, plan, body, report_name):
    """Pre-flight, output lock, then body(); always writes <report_name>.json on rank 0."""
    from training.common import loop, safety
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    report = {"stage": report_name, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "config": plan["config_paths"], "recipe_sha256": plan["recipe_sha256"], "start": args.start,
              "hardware": plan["hardware"]["name"], "versions": x.versions()}
    lock = safety.OutputLock(out)
    ok_lock, why = lock.acquire() if x.rank == 0 else (True, "")
    try:
        loop.agree(x, ok_lock, why or "output lock")
        ok, rep = True, None
        if x.rank == 0:
            try:
                rep = safety.preflight(plan, args, x, loop.search_dirs(args))
            except SystemExit as e:
                ok, rep = False, str(e)
        report["preflight"] = rep
        x.print0("preflight", json.dumps(rep, default=str)[:3000])
        loop.agree(x, ok, f"pre-flight ({rep})" if not ok else "")
        body(x, args, plan, report)
        report["ok"] = True
    except BaseException as e:
        report["ok"] = False
        report["error"] = f"{type(e).__name__}: {str(e)[:800]}"
        report["traceback_tail"] = traceback.format_exc()[-1500:]
        print(f"rank {x.rank} FAILED: {report['error']}", flush=True)
        raise
    finally:
        report["seconds"] = round(time.time() - loop.T_START)
        if x.rank == 0:
            (out / f"{report_name}.json").write_text(json.dumps(report, indent=1, default=str))
            lock.release()
    return report
