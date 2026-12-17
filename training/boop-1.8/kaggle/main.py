# Boop-1.8 on Kaggle (GPU T4 x2): the main run. Boop-1.7's size (8 layers), plan training/boop-1.8/plan.json,
# weights snapshots every 20M tokens for checkpoint selection (offline, dev data only), rolling checkpoints
# every 25 minutes in /kaggle/working/checkpoints; resumes from an attached earlier session's checkpoints if any.
import glob, hashlib, json, os, shutil, subprocess, sys, tarfile, time
from pathlib import Path

T0 = time.time()
OUT = Path("/kaggle/working")
WANT_CODE = "e1ec8a0304026072b5908730ae598bd77d8c92743d2016586c69e5725c4bd9dc"
REPORT = {"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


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
if REPORT["code_sha256"] != WANT_CODE:
    sys.exit(f"wrong code version {REPORT['code_sha256']}")
DATA = Path("/tmp/data"); shutil.copytree(DATA_IN, DATA, dirs_exist_ok=True)
CODE = Path("/tmp/code"); CODE.mkdir(exist_ok=True)
with tarfile.open(CODE_IN / "code.tgz") as t:
    t.extractall(CODE, filter="data")
TRAIN = CODE / "training/boop-1.8/train.py"
SHA17 = hashlib.sha256((CODE / "models/boop-1.7/boop-1.7.pt").read_bytes()).hexdigest()
print(subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout, flush=True)



prev = [str(Path(p).parent) for p in glob.glob("/kaggle/input/**/checkpoints/ckpt-*.pt", recursive=True)]
extra = ["--resume-from", prev[0]] if prev else []
cmd = ["torchrun", "--standalone", "--nproc_per_node=2", str(TRAIN), "--data", str(DATA), "--run", str(OUT),
       "--plan", str(CODE / "training/boop-1.8/plan.json"), "--device", "cuda", "--batch", "32", "--seq", "1024",
       "--workers", "2", "--compile", "--log-every", "20", "--eval-minutes", "3", "--eval-windows", "40",
       "--checkpoint-minutes", "25", "--keep", "3", "--snapshot-tokens", "20000000", "--max-hours", "11",
       "--host-label", "kaggle-t4x2", *extra]
say("running", " ".join(cmd))
with open(OUT / "train.log", "w") as f:
    p = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=CODE)
print(open(OUT / "train.log").read()[-3000:], flush=True)
REPORT.update(returncode=p.returncode, resumed_from=prev[:1], minutes=round((time.time() - T0) / 60, 1),
              snapshots=sorted(x.name for x in (OUT / "snapshots").glob("*.pt")),
              checkpoints=sorted(x.name for x in (OUT / "checkpoints").glob("*.pt")))
(OUT / "main.json").write_text(json.dumps(REPORT, indent=1))
print(json.dumps(REPORT, indent=1), flush=True)
