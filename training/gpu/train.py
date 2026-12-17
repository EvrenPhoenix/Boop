"""Boop GPU trainer entry point (Kaggle GPU T4 x2 by default). Launch with torchrun, one process per GPU:

    torchrun --standalone --nproc_per_node 2 training/gpu/train.py --data DATA --out OUT --start fresh
    torchrun --standalone --nproc_per_node 2 training/gpu/train.py --data DATA --out OUT --start resume

Order of work: pre-flight (config, data checksums, tokeniser, memory, start mode, output lock) ->
device identity -> numerical device checks (skippable on resumed sessions) -> eager/compiled timing
(--exec auto) -> training. --preflight-only stops after the checks. See docs/training.md.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from training.common import cli, config, loop  # noqa: E402
from training.gpu import backend as B  # noqa: E402


def body(x, args, plan, report):
    if args.skip_device_check:
        report["device_check"] = {"identity": B.device_identity(x), "numerical": "skipped"}
    else:
        report["device_check"] = B.device_check(x, args, plan)
        x.print0("device check passed", json.dumps(report["device_check"], default=str)[:1500])
    if args.preflight_only:
        report["note"] = "pre-flight only: no training"
        return
    if args.exec == "auto":
        cal, best = B.calibrate(x, args, plan)
        report["calibration"] = cal
    else:
        best = {"batch_per_gpu": args.batch, "compiled": args.exec == "compiled"}
    args.batch = best["batch_per_gpu"]
    args.accum = plan["global_rows_per_update"] // x.world // args.batch
    x.engine_options = {"compiled": best["compiled"]}
    report["chosen"] = {"batch_per_gpu": args.batch, "accum": args.accum, "compiled": best["compiled"]}
    x.print0("chosen", report["chosen"])
    x.torch.cuda.reset_peak_memory_stats(x.device)
    loop.train(x, args, plan, report)


def main(argv=None, device_layer=None):
    ap = cli.parser("t4x2", __doc__.split("\n\n")[0])
    ap.add_argument("--exec", choices=["auto", "eager", "compiled"], default="auto", help="auto times the configured candidates")
    ap.add_argument("--batch", type=int, default=8, help="micro-batch rows per GPU when --exec is not auto")
    args = cli.finish_args(ap.parse_args(argv))
    plan = config.load(args.model, args.hardware)
    x = (device_layer or B.G)(plan)
    B.install_prefetch()
    try:
        cli.run_session(x, args, plan, body, "gpu_report")
    finally:
        x.close()


if __name__ == "__main__":
    main()
