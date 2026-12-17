# Boop-1.8 on Kaggle (GPU T4 x2): smoke test.
# 1. verifies both datasets against their SHA-256 lists; 2. reports the GPUs;
# 3. measures two-GPU training speed (torchrun, DistributedDataParallel) for 8 and 12 layers,
#    16 and 32 windows of 1,024 tokens per GPU, with nvidia-smi sampled for memory and use per T4;
# 4. tests save and resume: a run stopped at step 30 and resumed from /kaggle/working/checkpoints
#    to step 60, against a run straight to step 60.
import glob, hashlib, json, os, shutil, subprocess, sys, tarfile, threading, time
from pathlib import Path

T0 = time.time()
OUT = Path("/kaggle/working"); OUT.mkdir(exist_ok=True)
REPORT = {"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def say(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


def dataset(marker):
    hits = glob.glob(f"/kaggle/input/**/{marker}", recursive=True)
    if not hits:
        sys.exit(f"dataset with {marker} not found: {os.listdir('/kaggle/input')}")
    return Path(hits[0]).parent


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


DATA_IN = dataset("dialogue.train.bin")
CODE_IN = next((Path(p).parent for p in glob.glob("/kaggle/input/**/code.tgz", recursive=True) if "boop18-code" in p), None)
if CODE_IN is None:
    sys.exit(f"boop18-code not found: {glob.glob('/kaggle/input/**/code.tgz', recursive=True)}")
say("data", DATA_IN, "code", CODE_IN)
for d in (DATA_IN, CODE_IN):
    bad = verify(d)
    say("checksums", d.name, "all match" if not bad else f"MISMATCH {bad}")
    if bad:
        sys.exit(1)
REPORT["checksums"] = "all match"

# Local copies: the data on local disk for fast random reads, the code unpacked.
DATA = Path("/tmp/data"); shutil.copytree(DATA_IN, DATA, dirs_exist_ok=True)
CODE = Path("/tmp/code"); CODE.mkdir(exist_ok=True)
with tarfile.open(CODE_IN / "code.tgz") as t:
    t.extractall(CODE, filter="data")
TRAIN = CODE / "training/boop-1.8/train.py"

smi = subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout
print(smi, flush=True)
import torch
REPORT["torch"] = torch.__version__
REPORT["gpus"] = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
REPORT["capability"] = list(torch.cuda.get_device_capability(0))
REPORT["cpus"] = os.cpu_count()
say("torch", torch.__version__, "gpus", REPORT["gpus"], "capability", REPORT["capability"], "cpus", os.cpu_count())

SHA17 = hashlib.sha256((CODE / "models/boop-1.7/boop-1.7.pt").read_bytes()).hexdigest()


def plan(nl, tokens=10_000_000_000):
    p = {"seed": 18, "init": {"path": "models/boop-1.7/boop-1.7.pt", "sha256": SHA17},
         "model": {"n_layer": nl, "block_size": 1024}, "grow": {"insert_after": [1, 3, 5, 7]},
         "lr": 0.0005, "final_lr_ratio": 0.1, "warmup_tokens": 2_000_000, "decay_fraction": 0.3, "weight_decay": 0.1,
         "phases": [{"name": "smoke", "tokens": tokens, "mix": {"dialogue": 0.55, "long": 0.2, "names": 0.1, "books": 0.15}}]}
    f = Path(f"/tmp/plan-{nl}.json"); f.write_text(json.dumps(p)); return f


class Smi(threading.Thread):
    """Samples memory used and utilisation of each GPU every 3 seconds."""
    def __init__(self):
        super().__init__(daemon=True); self.rows = []; self.go = True
    def run(self):
        while self.go:
            q = subprocess.run(["nvidia-smi", "--query-gpu=index,memory.used,utilization.gpu", "--format=csv,noheader,nounits"],
                               capture_output=True, text=True).stdout
            self.rows.append([[int(v) for v in l.split(",")] for l in q.strip().splitlines()])
            time.sleep(3)


def launch(nl, batch, run, extra=(), minutes=2.5, nproc=2):
    cmd = ["torchrun", "--standalone", f"--nproc_per_node={nproc}", str(TRAIN), "--data", str(DATA), "--run", str(run),
           "--plan", str(plan(nl)), "--device", "cuda", "--batch", str(batch), "--seq", "1024", "--workers", "2",
           "--eval-minutes", "999", "--checkpoint-minutes", "999", "--log-every", "10", "--host-label", "kaggle-t4x2", *extra]
    if minutes:
        cmd += ["--max-hours", str(minutes / 60)]
    smi = Smi(); smi.start()
    t = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=CODE)
    smi.go = False; smi.join()
    recs = [json.loads(l) for l in p.stdout.splitlines() if l.startswith('{"step"')]
    if p.returncode != 0:
        print(p.stdout[-3000:], p.stderr[-5000:], flush=True)
    return p, recs, smi.rows, time.time() - t


speed = {}
for nl, batch, extra in [(8, 16, ()), (8, 32, ()), (12, 16, ()), (12, 32, ()), (8, 32, ("--compile",))]:
    key = f"{nl}L-b{batch}x2" + ("-compile" if extra else "")
    p, recs, rows, secs = launch(nl, batch, Path(f"/tmp/speed-{key}"), extra)
    steady = [r for r in recs if r["step"] >= 30]  # after warm-up (and compilation)
    if steady:
        tps = sum(r["tok_s"] for r in steady) / len(steady)
        busy = [g for snap in rows[len(rows) // 3:] for g in snap]  # skip start-up samples
        speed[key] = {"tokens_per_s": round(tps), "windows_per_s": round(tps / 1024, 1),
                      "peak_torch_gb_per_gpu": recs[-1].get("peak_gb"),
                      "nvidia_smi_max_mib_per_gpu": [max(g[1] for g in busy if g[0] == i) for i in (0, 1)],
                      "mean_util_pct_per_gpu": [round(sum(g[2] for g in busy if g[0] == i) / max(1, sum(1 for g in busy if g[0] == i))) for i in (0, 1)],
                      "steps": recs[-1]["step"], "last_loss": recs[-1]["loss"], "loss_scale": recs[-1].get("scale"),
                      "wall_s": round(secs)}
    else:
        speed[key] = {"error": (p.stderr or p.stdout)[-800:]}
    say(key, json.dumps(speed[key]))
REPORT["speed"] = speed

# One GPU, for the gain from the second.
p, recs, rows, secs = launch(12, 32, Path("/tmp/speed-1gpu"), nproc=1, minutes=2)
steady = [r for r in recs if r["step"] >= 30]
REPORT["one_gpu_12L_b32"] = {"tokens_per_s": round(sum(r["tok_s"] for r in steady) / len(steady))} if steady else {"error": p.stderr[-800:]}
say("one GPU", REPORT["one_gpu_12L_b32"])

# Save and resume, with rolling checkpoints in /kaggle/working/checkpoints.
ck = OUT / "checkpoints"
shutil.rmtree(ck, ignore_errors=True)
straight = Path("/tmp/resume-straight")
p1, r1, _, _ = launch(12, 32, straight, ("--stop-step", "60", "--check-windows", "60"), minutes=0)
p2, r2, _, _ = launch(12, 32, OUT, ("--stop-step", "30", "--check-windows", "30", "--checkpoint-minutes", "0.2"), minutes=0)
listing_after_stop = sorted(x.name for x in ck.glob("ckpt-*.pt"))
p3, r3, _, _ = launch(12, 32, Path("/tmp/resume-second"), ("--stop-step", "60", "--resume-from", str(ck)), minutes=0)
a = torch.load(straight / "checkpoints/ckpt-00000060.pt", weights_only=False)
b = torch.load(Path("/tmp/resume-second/checkpoints/ckpt-00000060.pt"), weights_only=False)
diff = max((a["model"][k] - b["model"][k]).abs().max().item() for k in a["model"])
rel = max(((a["model"][k] - b["model"][k]).norm() / (a["model"][k].norm() + 1e-12)).item() for k in a["model"])
REPORT["resume"] = {
    "straight_ok": p1.returncode == 0, "stopped_ok": p2.returncode == 0, "resumed_ok": p3.returncode == 0,
    "window_check_passed": "window check passed" in p1.stdout and "window check passed" in p2.stdout,
    "resumed_line": next((l for l in p3.stdout.splitlines() if l.startswith("resumed")), None),
    "checkpoints_after_stop": listing_after_stop,
    "loss_straight": {r["step"]: r["loss"] for r in r1}, "loss_stopped_then_resumed": {**{r["step"]: r["loss"] for r in r2}, **{r["step"]: r["loss"] for r in r3}},
    "max_abs_weight_diff_at_60": diff, "max_rel_weight_diff_at_60": rel,
    "steps": [a["state"]["step"], b["state"]["step"]], "next_window": [a["state"]["next_window"], b["state"]["next_window"]],
}
say("resume", json.dumps(REPORT["resume"]))
# Keep only small files in the output.
for f in ck.glob("*"):
    f.unlink()
REPORT["minutes"] = round((time.time() - T0) / 60, 1)
(OUT / "smoke.json").write_text(json.dumps(REPORT, indent=1))
print(json.dumps(REPORT, indent=1), flush=True)
