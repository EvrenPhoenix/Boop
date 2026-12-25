"""Boop TPU trainer entry point (Kaggle TPU v5e-8 by default). One process per chip via torch_xla.launch:

    python training/tpu/train.py --data DATA --out OUT --start fresh
    python training/tpu/train.py --data DATA --out OUT --start resume

Order of work: pre-flight (config, data checksums, tokeniser, memory, start mode, output lock) ->
eight-chip device checks with flash-attention validation and micro-batch calibration (skippable on
resumed sessions, which then use --batch/--accum and --attn) -> training. --preflight-only stops after
the checks. See docs/training.md.
"""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from training.common import cli, config, loop  # noqa: E402


def body(x, args, plan, report):
    from training.tpu import backend as B
    if args.skip_device_check:
        if x.world != plan["hardware"]["devices"]:
            raise SystemExit(f"expected {plan['hardware']['devices']} TPU chips, found {x.world}")
        report["device_check"] = {"world": x.world, "numerical": "skipped"}
        best = {"batch_per_chip": args.batch, "accum": args.accum}
        x.engine_options = {"attn": args.attn}
    else:
        dc = {}
        best = B.device_check(x, args, plan, dc)
        report["device_check"] = dc
        x.engine_options = {"attn": dc.get("attention_used", "sdpa")}
        x.print0("device check passed", json.dumps({k: dc.get(k) for k in ("calibration_choice", "attention_used", "loss_normalisation")}, default=str))
        if not best:
            raise SystemExit("no calibration candidate fitted in memory")
    if args.preflight_only:
        report["note"] = "pre-flight only: no training"
        return
    args.batch, args.accum = best["batch_per_chip"], best["accum"]
    if args.batch * args.accum * x.world != plan["global_rows_per_update"]:
        raise SystemExit(f"batch {args.batch} x accum {args.accum} x {x.world} chips != {plan['global_rows_per_update']} rows")
    report["chosen"] = {"batch_per_chip": args.batch, "accum": args.accum, "attention": x.engine_options["attn"]}
    loop.train(x, args, plan, report)


def worker(*a):
    args = a[-1]  # torch_xla.launch and xmp.spawn differ in whether they pass the process index
    from training.tpu import backend as B
    plan = config.load(args.model, args.hardware)
    x = B.X(plan)
    cli.run_session(x, args, plan, body, "tpu_report")


def single_host_env():
    """Kaggle's TPU image presets variables for a multi-host job. With them, every one of the eight processes
    fails at start-up ("Expected 8 worker addresses, got 1"); PyTorch/XLA's own Kaggle example removes them."""
    preset = {k: v for k, v in sorted(os.environ.items()) if k.startswith(("TPU_", "CLOUD_TPU_", "PJRT_", "XLA_"))}
    print("TPU environment before launch:", preset, flush=True)  # for diagnosing a failed start; no secrets
    for name in ("TPU_PROCESS_ADDRESSES", "CLOUD_TPU_TASK_ID"):
        os.environ.pop(name, None)


def main(argv=None):
    ap = cli.parser("v5e-8", __doc__.split("\n\n")[0])
    ap.add_argument("--batch", type=int, default=8, help="micro-batch rows per chip with --skip-device-check")
    ap.add_argument("--accum", type=int, default=2, help="accumulation steps with --skip-device-check")
    ap.add_argument("--attn", choices=["sdpa", "flash"], default="flash", help="attention with --skip-device-check")
    args = cli.finish_args(ap.parse_args(argv))
    config.load(args.model, args.hardware)  # fail fast on a bad config before spawning eight workers
    single_host_env()
    import torch_xla
    if hasattr(torch_xla, "launch"):
        torch_xla.launch(worker, args=(args,))
    else:
        import torch_xla.distributed.xla_multiprocessing as xmp
        xmp.spawn(worker, args=(args,), nprocs=None)


if __name__ == "__main__":
    main()
