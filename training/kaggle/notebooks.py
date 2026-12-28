"""The two permanent Boop trainer notebooks: generate them, build their Kaggle copies, push them safely.

    python training/kaggle/notebooks.py write                       # regenerate notebooks/*.ipynb (git copies)
    python training/kaggle/notebooks.py build gpu --out DIR         # Kaggle copy with the code bundle embedded
    python training/kaggle/notebooks.py push gpu --out DIR          # Quick Save on Kaggle: no cell runs
    python training/kaggle/notebooks.py push gpu --out DIR --set ACTION=train --set START=resume \\
        --run --owner-authorised                                    # starts an accelerator session

Notebook A, boop-gpu-trainer: Kaggle GPU T4 x2 -> training/gpu/train.py under torchrun.
Notebook B, boop-tpu-trainer: Kaggle TPU v5e-8 -> training/tpu/train.py under torch_xla.

Safety: the git copies and every Kaggle copy default to ACTION = "none", which starts nothing even under
"Save & Run All". A push without --run is a Quick Save (the Kaggle CLI's --no-run: "the version is
created but no cell is executed") and attaches no accelerator. A push with --run needs
--owner-authorised, refuses while any Boop kernel on the account is QUEUED or RUNNING, and is the
only path in this repository that starts an accelerator.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from training.kaggle.bundle import OWNER, TRAINING_TREES, b64, build, files_of, git_describe  # noqa: E402
from training.kaggle.make_kernel import metadata  # noqa: E402

KINDS = {
    "gpu": dict(slug="boop-gpu-trainer", title="Boop GPU Trainer", hardware="t4x2", accel="NvidiaTeslaT4",
                entry="training/gpu/train.py", launch='[sys.executable, "-m", "torch.distributed.run", "--standalone", "--nproc_per_node", "2"]',
                what="Kaggle **GPU T4 x2** (two NVIDIA Tesla T4)", extra_settings='EXEC = "auto"           # "auto" times eager and compiled; or "eager" | "compiled"\n',
                extra_args='if EXEC != "auto":\n        cmd += ["--exec", EXEC]\n'),
    "tpu": dict(slug="boop-tpu-trainer", title="Boop TPU Trainer", hardware="v5e-8", accel="TpuV5E8",
                entry="training/tpu/train.py", launch="[sys.executable]",
                what="Kaggle **TPU v5e-8** (eight chips)",
                extra_settings='BATCH, ACCUM, ATTN = 8, 2, "flash"  # used only with SKIP_DEVICE_CHECK (resumed sessions)\n',
                extra_args='if SKIP_DEVICE_CHECK:\n        cmd += ["--batch", str(BATCH), "--accum", str(ACCUM), "--attn", ATTN]\n'),
}
DATA_SOURCE = f"{OWNER}/boop2-data-build"
SETTING_KEYS = {"ACTION": ("none", "preflight", "train"), "START": ("fresh", "resume")}


def cells(kind):
    k = KINDS[kind]
    intro = f"""# {k['title']}

Trains a Boop model on {k['what']} with the shared Boop training system
([training/](https://github.com/EvrenPhoenix/Boop/tree/main/training), docs in `docs/training.md`).

**Nothing trains unless you ask.** Opening, importing or running this notebook as it is does nothing:
`ACTION` below is `"none"`. To train, set `ACTION = "train"` and choose `START` explicitly, then run all.

| ACTION | what happens |
|---|---|
| `"none"` | prints this guidance and stops |
| `"preflight"` | config, data checksums, tokeniser, memory, start-mode and device checks; no training |
| `"train"` | the checks, then training until the phases finish, a budget or the session limit |

`START = "fresh"` builds new weights and refuses if compatible checkpoints are attached or present.
`START = "resume"` continues the newest trusted compatible checkpoint and refuses if there is none or it
already finished. Inputs needed: the data build (`{DATA_SOURCE}`) and, to resume, the output of the
previous session."""
    settings = f'''# Settings: the only cell to edit.
ACTION = "none"           # "none" | "preflight" | "train"
START = "resume"          # "fresh" | "resume"   (explicit; see the table above)
MODEL = "boop-2"          # configs/models/<MODEL>.json
HARDWARE = "{k['hardware']}"        # configs/{kind}/<HARDWARE>.json
MAX_HOURS = None          # stop earlier than the hardware session cap
MAX_UPDATES = None        # stop after this many updates in this session
STOP_AFTER_PHASE = None   # e.g. "pretrain"
SKIP_DEVICE_CHECK = False # True on resumed sessions: identity check only, saves time
INIT_WEIGHTS = None       # START = "fresh" from a portable weights file
DATA = None               # None: find the data build under /kaggle/input
OUT = "/kaggle/working"
{k['extra_settings']}'''
    code = '''# Load the Boop training code: the embedded, hash-checked bundle on Kaggle, or this repository locally.
import base64, glob, hashlib, io, json, os, subprocess, sys, tarfile, time
from pathlib import Path

BUNDLE_SHA256 = None  # filled in the Kaggle copy by training/kaggle/notebooks.py
BUNDLE_GIT = None
BUNDLE = None

if BUNDLE:
    blob = base64.b64decode(BUNDLE)
    assert hashlib.sha256(blob).hexdigest() == BUNDLE_SHA256, "code bundle does not match its SHA-256"
    CODE = Path("/tmp/boop-code")
    CODE.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as t:
        t.extractall(CODE, filter="data")
else:
    CODE = next((p for p in [Path.cwd(), *Path.cwd().parents] if (p / "training/common/loop.py").exists()), None)
    assert CODE, "no embedded code bundle and not inside a Boop repository checkout"
print("Boop code:", CODE, "| bundle", BUNDLE_SHA256 or "none (repository checkout)", "| git", BUNDLE_GIT or "local")'''
    run = f'''# Run the chosen action.
INPUT_ROOT = "/kaggle/input"

def mounted(path, wait=300):
    """A configured input file, or the same file wherever this session mounted it. CPU sessions use
    notebooks/<owner>/<notebook>/... under the input root; other session types may not, or may mount late."""
    if not path or not str(path).startswith(INPUT_ROOT + "/"):
        return path
    parts = str(path)[len(INPUT_ROOT) + 1:].split("/")
    if parts[0] in ("notebooks", "datasets"):
        parts = parts[2:]
    end = time.time() + wait
    while True:
        if os.path.exists(path):
            return str(path)
        hits = glob.glob(os.path.join(INPUT_ROOT, "**", *parts), recursive=True)
        if len(hits) == 1:
            print("found", path, "at", hits[0], flush=True)
            return hits[0]
        if hits or time.time() >= end:
            break
        time.sleep(15)
    for d, _, files in os.walk(INPUT_ROOT):
        if d[len(INPUT_ROOT):].count("/") <= 4:
            print(d, len(files), sorted(files)[:8], flush=True)
    raise SystemExit(f"input not found (or found more than once): {{path}}")

def data_dir():
    if DATA:
        return os.path.dirname(mounted(os.path.join(DATA, "manifest.json")))
    hits = [h for h in sorted(glob.glob("/kaggle/input/**/manifest.json", recursive=True))
            if os.path.exists(os.path.join(os.path.dirname(h), "SHA256SUMS.txt"))]
    if not hits:
        raise SystemExit("attach the Boop data build ({DATA_SOURCE}) as an input")
    return os.path.dirname(hits[0])

assert ACTION in ("none", "preflight", "train"), f"unknown ACTION {{ACTION!r}}"
assert START in ("fresh", "resume"), f"unknown START {{START!r}}"
if ACTION == "none":
    print("ACTION is 'none': nothing was started. Set ACTION and START in the settings cell to run.")
else:
    cmd = {k['launch']} + [str(CODE / "{k['entry']}"), "--model", MODEL, "--hardware", HARDWARE,
                           "--data", data_dir(), "--out", OUT, "--start", START]
    if ACTION == "preflight":
        cmd.append("--preflight-only")
    for flag, value in (("--max-hours", MAX_HOURS), ("--max-updates", MAX_UPDATES),
                        ("--stop-after-phase", STOP_AFTER_PHASE), ("--init-weights", mounted(INIT_WEIGHTS))):
        if value is not None:
            cmd += [flag, str(value)]
    if SKIP_DEVICE_CHECK:
        cmd.append("--skip-device-check")
    {k['extra_args']}    env = dict(os.environ, PYTHONPATH=f"{{CODE}}{{os.pathsep}}{{CODE / 'src'}}", BOOP_CODE_SHA256=BUNDLE_SHA256 or "")
    print("running:", " ".join(cmd), flush=True)
    rc = subprocess.run(cmd, cwd=CODE, env=env).returncode
    rep = Path(OUT) / "{kind}_report.json"
    if rep.exists():
        r = json.loads(rep.read_text())
        print(json.dumps({{k: r.get(k) for k in ("ok", "error", "start", "finished", "stopped_because", "chosen", "counters", "seconds")}}, indent=1)[:4000])
    if rc:
        raise SystemExit(f"trainer exited with {{rc}}; see the log above and {{rep}}")'''
    after = """## After a session

* Outputs: `checkpoints/` (resumable), `weights/` (portable, per finished phase), `snapshots/` (best and periodic
  model-only files), `train_log.jsonl`, `eval_log.jsonl` and the report JSON.
* To continue: attach this session's output as an input of the next session, set `START = "resume"` (and
  usually `SKIP_DEVICE_CHECK = True`), run all. See `docs/training.md` for the exact steps and for moving
  weights between the GPU and TPU trainers."""
    return [("markdown", intro), ("code", settings), ("code", code), ("code", run), ("markdown", after)]


def notebook(kind, settings=None, bundle=None):
    cs = cells(kind)
    out = []
    for i, (t, src) in enumerate(cs):
        if i == 1 and settings:
            src = apply_settings(src, settings)
        if i == 2 and bundle:
            blob, sha, git = bundle
            src = src.replace("BUNDLE_SHA256 = None", f'BUNDLE_SHA256 = "{sha}"', 1)
            src = src.replace("BUNDLE_GIT = None", f'BUNDLE_GIT = "{git}"', 1)
            src = src.replace("BUNDLE = None", f'BUNDLE = "{b64(blob)}"', 1)
        c = {"cell_type": t, "id": f"boop-{kind}-{i}", "metadata": {}, "source": src.splitlines(keepends=True)}
        if t == "code":
            c.update(execution_count=None, outputs=[])
        out.append(c)
    return {"cells": out, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                       "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}


def apply_settings(src, settings):
    for key, value in settings.items():
        if key in SETTING_KEYS and value not in SETTING_KEYS[key]:
            raise SystemExit(f"{key} must be one of {SETTING_KEYS[key]}")
        pat = re.compile(rf"^{key} = .*?(\s+#.*)?$", re.M)
        if not pat.search(src):
            raise SystemExit(f"unknown setting {key}")
        lit = repr(value) if not (value in ("None", "True", "False") or re.fullmatch(r"-?\d+(\.\d+)?", str(value))) else value
        src = pat.sub(lambda m: f"{key} = {lit}{m.group(1) or ''}", src, count=1)
    return src


def settings_of(nb):
    src = "".join(nb["cells"][1]["source"])
    env = {}
    exec(compile(src, "settings", "exec"), {}, env)  # the settings cell is plain assignments
    return env


def write_git_copies():
    d = ROOT / "notebooks"
    d.mkdir(exist_ok=True)
    for kind, k in KINDS.items():
        (d / f"{k['slug']}.ipynb").write_text(json.dumps(notebook(kind), indent=1, ensure_ascii=False) + "\n")
        print("wrote", d / f"{k['slug']}.ipynb")


def build_kaggle(kind, out, settings, accelerator, resume_from):
    k = KINDS[kind]
    blob, sha = build(files_of(TRAINING_TREES))
    nb = notebook(kind, settings, (blob, sha, git_describe()))
    folder = Path(out).expanduser() / k["slug"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{k['slug']}.ipynb").write_text(json.dumps(nb))
    meta = metadata(k["slug"], k["accel"] if accelerator else None, False, [DATA_SOURCE] + list(resume_from or []),
                    code_file=f"{k['slug']}.ipynb", kernel_type="notebook")
    meta["title"] = k["title"]
    (folder / "kernel-metadata.json").write_text(json.dumps(meta, indent=1))
    return folder, sha, settings_of(nb)


def session_status(ref):
    return subprocess.run(["kaggle", "kernels", "status", ref], capture_output=True, text=True).stdout


def boop_sessions_active():
    """Slugs of the owner's Boop kernels that are QUEUED or RUNNING (Kaggle CLI)."""
    lst = subprocess.run(["kaggle", "kernels", "list", "--mine", "--page-size", "100", "--csv"], capture_output=True, text=True)
    if lst.returncode:
        raise SystemExit("could not list Kaggle kernels: " + lst.stderr[-300:])
    refs = [line.split(",")[0] for line in lst.stdout.splitlines()[1:] if line.split(",")[0].startswith(f"{OWNER}/boop")]
    busy = []
    for ref in refs:
        s = session_status(ref)
        if "RUNNING" in s or "QUEUED" in s:
            busy.append(ref)
    return busy


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("write")
    for name in ("build", "push"):
        p = sub.add_parser(name)
        p.add_argument("kind", choices=sorted(KINDS))
        p.add_argument("--out", required=True, help="private folder for the Kaggle copy (not in git: it embeds the code)")
        p.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="settings for this Kaggle copy")
        p.add_argument("--resume-from", action="append", default=[], help="kernel whose output to attach (owner/slug)")
        if name == "push":
            p.add_argument("--run", action="store_true", help="start a session (needs --owner-authorised)")
            p.add_argument("--owner-authorised", action="store_true", help="the owner explicitly authorised this accelerator run")
            p.add_argument("--supersede-queued", action="store_true",
                           help="submit although this notebook's own earlier version is still QUEUED (use when that one is broken)")
    a = ap.parse_args(argv)
    if a.cmd == "write":
        write_git_copies()
        return
    settings = dict(kv.split("=", 1) for kv in a.set)
    run = a.cmd == "push" and a.run
    folder, sha, s = build_kaggle(a.kind, a.out, settings, accelerator=run, resume_from=a.resume_from)
    print(json.dumps({"folder": str(folder), "code_sha256": sha, "settings": s, "accelerator": run}, default=str))
    if a.cmd == "build":
        return
    if run:
        if not a.owner_authorised:
            raise SystemExit("refused: --run starts an accelerator session; add --owner-authorised only with the owner's explicit permission")
        if s["ACTION"] == "none":
            raise SystemExit("refused: --run with ACTION 'none' would spend a session doing nothing")
        busy = boop_sessions_active()
        own = f"{OWNER}/{KINDS[a.kind]['slug']}"
        if a.supersede_queued and busy == [own] and "QUEUED" in session_status(own):
            print(f"note: {own} has a queued version; submitting a newer one on request")
        elif busy:
            raise SystemExit(f"refused: Boop sessions already queued or running: {busy}")
        cmd = ["kaggle", "kernels", "push", "-p", str(folder)]
    else:
        if s["ACTION"] != "none":
            raise SystemExit("refused: a Quick Save copy must keep ACTION 'none'")
        cmd = ["kaggle", "kernels", "push", "-p", str(folder), "--no-run"]
    print("+", " ".join(cmd), flush=True)
    sys.exit(subprocess.run(cmd).returncode)


if __name__ == "__main__":
    main()
