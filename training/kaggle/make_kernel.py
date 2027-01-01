"""Build a private Kaggle script kernel for a Boop data or evaluation stage.

    python training/kaggle/make_kernel.py --stage data-build --out ~/boop-private/kernels

The kernel is one self-extracting Python file: a deterministic code bundle (training/kaggle/bundle.py)
with its SHA-256 written into the runner. On Kaggle it checks the fingerprint, unpacks to
/tmp/boop-code (never into the output folder) and runs the stage. Kernel versions are immutable, so a
version number pins the exact code. Training does not use this file: it runs from the two trainer
notebooks (training/kaggle/notebooks.py).

Building a kernel folder starts nothing. `kaggle kernels push -p <folder>` DOES start a session; for
accelerator stages, only push with the owner's explicit authorisation (docs/training.md).
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from training.kaggle.bundle import DATA_TREES, OWNER, TRAINING_TREES, b64, build, files_of, git_describe  # noqa: E402

DATA_IN = f"{OWNER}/boop2-data-build"
STAGES = {
    "data-acquire": dict(slug="boop2-data-acquire", accel=None, internet=True, trees=DATA_TREES,
                         cmd=["python", "-I", "datasets/boop-2/acquire.py", "--out", "/kaggle/working/raw"]),
    "data-build": dict(slug="boop2-data-build", accel=None, internet=False, trees=DATA_TREES,
                       kernel_sources=[f"{OWNER}/boop2-data-acquire"],
                       cmd=["python", "-I", "datasets/boop-2/build.py", "--raw", "@INPUT(acquire.json)",
                            "--out", "/kaggle/working/data", "--work", "/tmp/boop-work"]),
}
LAUNCH = {"gpu": ["python", "-I", "-m", "torch.distributed.run", "--standalone", "--nproc_per_node", "2"], "tpu": ["python", "-I"]}
for _hw, _shape in (("gpu", "NvidiaTeslaT4"), ("tpu", "TpuV5E8")):
    for _mode in ("dev", "quant", "test", "final"):
        STAGES[f"eval-{_mode}-{_hw}"] = dict(
            slug=f"boop2-eval-{_mode}-{_hw}", accel=_shape, internet=False, trees=TRAINING_TREES,
            kernel_sources=[DATA_IN], dataset_sources=[f"{OWNER}/boop2-baselines"],
            cmd=LAUNCH[_hw] + ["evaluations/boop-2/eval2.py", "--backend", _hw, "--mode", _mode,
                               "--data", "@INPUT(data/manifest.json)", "--out", "/kaggle/working",
                               "--baselines", "@INPUT(test_probes.jsonl)"])

STAGES["chat-data"] = dict(
    slug="boop2-chat-data", accel=None, internet=True,
    trees=DATA_TREES + ["datasets/boop-2-chat", "datasets/boop-1.7/v6", "docs/boop-2/PERSONALITY.md",
                        "evaluations/boop-2/gpt1/probe_ngrams.json",
                        # boop_classic reads these two only to leave their names and answers out of what it writes
                        "datasets/boop-1.7/v6/dev_probes.jsonl", "datasets/boop-1.7/v6/test_probes.jsonl"],
    kernel_sources=[DATA_IN, f"{OWNER}/boop2-data-acquire"],
    cmd=["python", "-I", "datasets/boop-2-chat/build_chat.py", "--raw", "/tmp/raw-chat", "--download",
         "--base", "@INPUT(data/manifest.json)", "--oasst-raw", "@INPUT(acquire.json)", "--out", "/kaggle/working/data"])
STAGES["cpt-data"] = dict(  # CPU only: round-two continued-pre-training data (datasets/boop-2-cpt)
    slug="boop2-cpt-data", accel=None, internet=True, trees=DATA_TREES + ["datasets/boop-2-chat", "datasets/boop-2-cpt"],
    kernel_sources=[DATA_IN, f"{OWNER}/boop2-data-acquire"],
    cmd=["python", "-I", "datasets/boop-2-cpt/build_cpt.py", "--raw", "@INPUT(acquire.json)", "--base", "@INPUT(data/manifest.json)",
         "--openstax-raw", "/tmp/openstax", "--download", "--out", "/kaggle/working/data"])
STAGES["cpt-k2-data"] = dict(  # CPU only: k2 continued-pre-training data (datasets/boop-2-cpt/build_k2.py)
    slug="boop2-cpt-k2-data", accel=None, internet=True, trees=DATA_TREES + ["datasets/boop-2-chat", "datasets/boop-2-cpt", "docs/boop-2/PERSONALITY.md"],
    kernel_sources=[DATA_IN],
    cmd=["python", "-I", "datasets/boop-2-cpt/build_k2.py", "--base", "@INPUT(data/manifest.json)", "--raw", "/tmp/k2-raw",
         "--download", "--out", "/kaggle/working/data"])
STAGES["open-gen"] = dict(  # CPU only: conversations from an open-weight model (datasets/boop-2-chat/gen_open.py)
    slug="boop2-open-gen", accel=None, internet=True, trees=["datasets/boop-2-chat/gen_open.py"],
    cmd=["python", "-I", "datasets/boop-2-chat/gen_open.py", "--out", "/kaggle/working"])
STAGES["open-gen-tpu"] = dict(  # TPU: conversations from Qwen3-32B (datasets/boop-2-chat/gen_tpu.py)
    slug="boop2-open-gen-tpu", accel="TpuV5E8", internet=True,
    trees=["datasets/boop-2-chat/gen_open.py", "datasets/boop-2-chat/gen_tpu.py"],
    cmd=["python", "-I", "datasets/boop-2-chat/gen_tpu.py", "--out", "/kaggle/working"])
STAGES["open-gen-gpu"] = dict(  # GPU: conversations from Qwen3-14B with vLLM, one process per T4 (datasets/boop-2-chat/gen_vllm.py)
    slug="boop2-open-gen-gpu", accel="NvidiaTeslaT4", internet=True,
    trees=["datasets/boop-2-chat/gen_open.py", "datasets/boop-2-chat/gen_vllm.py"],
    cmd=["python", "-I", "datasets/boop-2-chat/gen_vllm.py", "--out", "/kaggle/working"])
STAGES["chat-exp-gpu"] = dict(
    slug="boop2-chat-exp", accel="NvidiaTeslaT4", internet=False,
    trees=TRAINING_TREES + ["training/kaggle/chat_experiments.py", "training/kaggle/plans"],
    kernel_sources=[f"{OWNER}/boop2-chat-data", f"{OWNER}/boop-gpu-trainer"],
    cmd=["python", "-I", "training/kaggle/chat_experiments.py", "--plan", "@ARG(plan)", "--data", "@INPUT(samples.jsonl)",
         "--out", "/kaggle/working"])
STAGES["penalty-gpu"] = dict(  # decode-only studies on round-two weights; its own slug keeps boop2-chat-exp's output intact
    slug="boop2-penalty-study", accel="NvidiaTeslaT4", internet=False,
    trees=TRAINING_TREES + ["training/kaggle/chat_experiments.py", "training/kaggle/plans"],
    kernel_sources=[f"{OWNER}/boop2-chat-data", f"{OWNER}/boop-gpu-trainer", f"{OWNER}/boop2-chat-exp"],
    cmd=["python", "-I", "training/kaggle/chat_experiments.py", "--plan", "@ARG(plan)", "--data", "@INPUT(samples.jsonl)",
         "--out", "/kaggle/working"])
STAGES["round2b-gpu"] = dict(  # round two phase B: k1, c5 on k1, matched c5 control, DEV/DEV2 evaluation (no FINAL)
    slug="boop2-round2b", accel="NvidiaTeslaT4", internet=False,
    trees=TRAINING_TREES + ["training/kaggle/chat_experiments.py", "training/kaggle/plans"],
    kernel_sources=[f"{OWNER}/boop2-chat-data-c5", f"{OWNER}/boop2-cpt-data", f"{OWNER}/boop-gpu-trainer"],
    dataset_sources=[f"{OWNER}/boop2-baselines"],
    cmd=["python", "-I", "training/kaggle/chat_experiments.py", "--plan", "@ARG(plan)", "--data", "@INPUT(mix_c5.train.tokens.npy)",
         "--out", "/kaggle/working"])
STAGES["round2c-gpu"] = dict(  # Boop 2 phase B (after Start): fine-tunes from k1-end on the c5v2 and c6 builds
    slug="boop2-phaseb-c1", accel="NvidiaTeslaT4", internet=False,
    trees=TRAINING_TREES + ["training/kaggle/chat_experiments.py", "training/kaggle/plans"],
    kernel_sources=[f"{OWNER}/boop2-chat-data-c6", f"{OWNER}/boop2-chat-data-c5v2", f"{OWNER}/boop-gpu-trainer",
                    f"{OWNER}/boop2-round2b-r2"],
    cmd=["python", "-I", "training/kaggle/chat_experiments.py", "--plan", "@ARG(plan)", "--data", "@INPUT(mix_c6.train.tokens.npy)",
         "--out", "/kaggle/working"])
STAGES["phaseb-gpu"] = dict(  # Boop 2 phase B cycles: give --slug and attach the data builds with --kernel-source
    slug="boop2-phaseb", accel="NvidiaTeslaT4", internet=False,
    trees=TRAINING_TREES + ["training/kaggle/chat_experiments.py", "training/kaggle/plans"],
    kernel_sources=[f"{OWNER}/boop-gpu-trainer", f"{OWNER}/boop2-round2b-r2"],
    cmd=["python", "-I", "training/kaggle/chat_experiments.py", "--plan", "@ARG(plan)", "--data", "@INPUT(sft.dev.tokens.npy)",
         "--out", "/kaggle/working"])
STAGES["eval-all-gpu"] = dict(
    slug="boop2-eval-gpu", accel="NvidiaTeslaT4", internet=False, trees=TRAINING_TREES,
    kernel_sources=[DATA_IN, f"{OWNER}/boop-gpu-trainer"], dataset_sources=[f"{OWNER}/boop2-baselines"],
    cmd=["python", "-I", "evaluations/boop-2/run_all.py", "--data", "@INPUT(data/manifest.json)",
         "--baselines", "@INPUT(test_probes.jsonl)", "--out", "/kaggle/working"])

RUNNER = r'''# Boop private Kaggle stage: {stage}. Generated by training/kaggle/make_kernel.py; do not edit.
import base64, glob, hashlib, io, os, subprocess, sys, tarfile
BUNDLE_SHA256 = "{sha}"
STAGE_ARGS = {args!r}
CMD = {cmd!r}
blob = base64.b64decode(BUNDLE)
assert hashlib.sha256(blob).hexdigest() == BUNDLE_SHA256, "code bundle hash mismatch"
code = "/tmp/boop-code"
os.makedirs(code, exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as t:
    t.extractall(code, filter="data")
def resolve(a):
    if a.startswith("@INPUT(") and a.endswith(")"):
        want = a[7:-1]
        hits = sorted(glob.glob("/kaggle/input/**/" + want, recursive=True))
        if not hits:
            sys.exit("missing input " + want)
        return os.path.dirname(hits[0])
    if a.startswith("@ARG(") and a.endswith(")"):
        return STAGE_ARGS[a[5:-1]]
    return a
cmd = [resolve(a) for a in CMD] + STAGE_ARGS.get("extra", [])
os.makedirs("/kaggle/working", exist_ok=True)
open("/kaggle/working/code_sha256.txt", "w").write(BUNDLE_SHA256 + "\n")
print("boop stage {stage}, code", BUNDLE_SHA256, "git {git}", "cmd", cmd, flush=True)
env = dict(os.environ, PYTHONPATH=code + os.pathsep + os.path.join(code, "src"), BOOP_CODE_SHA256=BUNDLE_SHA256)
sys.exit(subprocess.run(cmd, cwd=code, env=env).returncode)
'''


def metadata(slug, accel, internet, kernel_sources=(), dataset_sources=(), code_file="run.py", kernel_type="script"):
    return {"id": f"{OWNER}/{slug}", "title": slug, "code_file": code_file, "language": "python",
            "kernel_type": kernel_type, "is_private": True, "enable_gpu": accel == "NvidiaTeslaT4",
            "enable_tpu": accel == "TpuV5E8", "enable_internet": internet, "machine_shape": accel or "",
            "docker_image_pinning_type": "latest", "dataset_sources": list(dataset_sources), "competition_sources": [],
            "kernel_sources": list(kernel_sources), "model_sources": []}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--arg", action="append", default=[], help="key=value passed to the stage")
    ap.add_argument("--extra", action="append", default=[], help="one extra command-line argument (repeatable; use --extra=--flag)")
    ap.add_argument("--slug", help="override the kernel slug")
    ap.add_argument("--kernel-source", action="append", default=[], help="extra kernel output to attach")
    ap.add_argument("--dataset-source", action="append", default=[], help="extra private dataset to attach")
    a = ap.parse_args()
    st = dict(STAGES[a.stage])
    if a.slug:
        st["slug"] = a.slug
    blob, sha = build(files_of(st["trees"]))
    args = dict(kv.split("=", 1) for kv in a.arg)
    if a.extra:
        args["extra"] = a.extra
    out = Path(a.out).expanduser() / st["slug"]
    out.mkdir(parents=True, exist_ok=True)
    body = RUNNER.format(stage=a.stage, sha=sha, cmd=st["cmd"], args=args, git=git_describe())
    body = body.replace("blob = base64", "BUNDLE = " + repr(b64(blob)) + "\nblob = base64", 1)
    (out / "run.py").write_text(body)
    meta = metadata(st["slug"], st["accel"], st["internet"], st.get("kernel_sources", []) + a.kernel_source, st.get("dataset_sources", []) + a.dataset_source)
    (out / "kernel-metadata.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps({"dir": str(out), "code_sha256": sha, "bytes": len(body), "accelerator": st["accel"]}))


if __name__ == "__main__":
    main()
