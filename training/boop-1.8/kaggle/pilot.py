# Boop-1.8 on Kaggle (GPU T4 x2): the size pilot (evaluations/boop-1.8/RULES.md, amendment of 17 December 2026).
# For each shape (8 layers, and 12 grown from Boop-1.7's 8): measure its compiled two-GPU speed for three minutes,
# set its token budget to 20 minutes at that speed, then train it from Boop-1.7's weights on the same windows
# with the same schedule. Final weights and logs go to /kaggle/working; the decision is made offline on dev data.
import glob, hashlib, json, os, shutil, subprocess, sys, tarfile, time
from pathlib import Path

T0 = time.time()
OUT = Path("/kaggle/working")
MINUTES = 20
REPORT = {"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "minutes_per_shape": MINUTES}


def say(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


def verify(d):
    bad = []
    for line in (d / "SHA256SUMS.txt").read_text().splitlines():
        want, name = line.split()
        h = hashlib.sha256()
        with open(d / name, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 22), b""):
                h.update(chunk)
        if h.hexdigest() != want:
            bad.append(name)
    return bad


DATA_IN = Path(glob.glob("/kaggle/input/**/dialogue.train.bin", recursive=True)[0]).parent
CODE_IN = next(Path(p).parent for p in glob.glob("/kaggle/input/**/code.tgz", recursive=True) if "boop18-code" in p)
for d in (DATA_IN, CODE_IN):
    bad = verify(d)
    say("checksums", d, "all match" if not bad else f"MISMATCH {bad}")
    if bad:
        sys.exit(1)
REPORT["code_sha256"] = (CODE_IN / "SHA256SUMS.txt").read_text().split()[0]
DATA = Path("/tmp/data"); shutil.copytree(DATA_IN, DATA, dirs_exist_ok=True)
CODE = Path("/tmp/code"); CODE.mkdir(exist_ok=True)
with tarfile.open(CODE_IN / "code.tgz") as t:
    t.extractall(CODE, filter="data")
TRAIN = CODE / "training/boop-1.8/train.py"
SHA17 = hashlib.sha256((CODE / "models/boop-1.7/boop-1.7.pt").read_bytes()).hexdigest()
print(subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout, flush=True)


def plan(nl, tokens, name):
    p = {"seed": 18, "init": {"path": "models/boop-1.7/boop-1.7.pt", "sha256": SHA17},
         "model": {"n_layer": nl, "block_size": 1024}, "grow": {"insert_after": [1, 3, 5, 7]},
         "lr": 0.0005, "final_lr_ratio": 0.1, "warmup_tokens": 2_000_000, "decay_fraction": 0.3, "weight_decay": 0.1,
         "phases": [{"name": "pilot", "tokens": tokens, "mix": {"dialogue": 0.55, "long": 0.2, "names": 0.1, "books": 0.15}}]}
    f = OUT / f"{name}.json"; f.write_text(json.dumps(p, indent=1)); return f


def launch(plan_file, run, log, extra=()):
    cmd = ["torchrun", "--standalone", "--nproc_per_node=2", str(TRAIN), "--data", str(DATA), "--run", str(run),
           "--plan", str(plan_file), "--device", "cuda", "--batch", "32", "--seq", "1024", "--workers", "2", "--compile",
           "--log-every", "20", "--host-label", "kaggle-t4x2", *extra]
    with open(log, "w") as f:
        p = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=CODE)
    recs = [json.loads(l) for l in open(log) if l.startswith('{"step"')]
    if p.returncode != 0:
        print(open(log).read()[-4000:], flush=True)
    return p.returncode, recs


for nl in (8, 12):
    name = f"pilot-{nl}"
    # 1. Speed, compiled, for three minutes (not used for training).
    rc, recs = launch(plan(nl, 10_000_000_000, f"speed-{nl}"), Path(f"/tmp/speed-{nl}"), OUT / f"speed-{nl}.log",
                      ("--max-hours", "0.05", "--eval-minutes", "999", "--checkpoint-minutes", "999"))
    half = recs[len(recs) // 2:]
    tps = sorted(r["tok_s"] for r in half)[len(half) // 2]  # median of the second half, after compilation
    tokens = int(tps * MINUTES * 60) // 65536 * 65536
    say(f"{nl} layers: {tps:,} tokens/s compiled -> {tokens:,} tokens for {MINUTES} minutes")
    # 2. The pilot run itself.
    run = OUT / name
    t = time.time()
    rc, recs = launch(plan(nl, tokens, name), run, OUT / f"{name}.log",
                      ("--eval-minutes", "5", "--eval-windows", "40", "--checkpoint-minutes", "25", "--keep", "2"))
    secs = time.time() - t
    REPORT[name] = {"layers": nl, "speed_tokens_per_s": tps, "budget_tokens": tokens, "returncode": rc,
                    "wall_minutes": round(secs / 60, 1), "final_loss": recs[-1]["loss"] if recs else None,
                    "steps": recs[-1]["step"] if recs else None, "peak_gb": recs[-1].get("peak_gb") if recs else None}
    say(name, json.dumps(REPORT[name]))
    if rc == 0 and (run / "final.pt").exists():
        shutil.rmtree(run / "checkpoints", ignore_errors=True)  # final.pt holds the weights; keep the output small
    (OUT / "pilot.json").write_text(json.dumps(REPORT, indent=1))
REPORT["minutes"] = round((time.time() - T0) / 60, 1)
(OUT / "pilot.json").write_text(json.dumps(REPORT, indent=1))
print(json.dumps(REPORT, indent=1), flush=True)
