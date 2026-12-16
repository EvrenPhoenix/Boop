"""Measure Boop-1.7 candidate training throughput on this machine (random tokens; speed only).

    python training/boop-1.7/bench.py --shapes 320x8 384x6 --seq 512 1024 --bf16 0 1
"""
import argparse, json, os, platform, resource, time

import torch

from boop.swiglu import SwiGLUBoop, SwiGLUConfig


def run(d, L, V, T, tokens, bf16, compile_, steps, ff=None, pointer=True):
    H = d // 64
    ff = ff or int(round(8 / 3 * d / 32)) * 32
    cfg = SwiGLUConfig(vocab_size=V, block_size=T, n_layer=L, n_head=H, n_embd=d, ff_hidden=ff)
    torch.manual_seed(0)
    m = SwiGLUBoop(cfg)
    if not pointer:
        m.pointer_logits = lambda h, idx, logits: logits
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=0.1, fused=False)
    B = max(1, tokens // T)
    fn = torch.compile(m) if compile_ else m
    x = torch.randint(0, V, (B, T)); y = torch.randint(0, V, (B, T))
    times = []
    for i in range(steps + 2):
        t0 = time.perf_counter()
        with torch.autocast("cpu", dtype=torch.bfloat16, enabled=bool(bf16)):
            _, loss = fn(x, y)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        if i >= 2:
            times.append(time.perf_counter() - t0)
    s = sorted(times)[len(times) // 2]
    return {"d": d, "L": L, "V": V, "ff": ff, "T": T, "B": B, "bf16": bf16, "compile": compile_, "pointer": pointer,
            "params": m.num_params(), "sec_per_step": round(s, 3), "tokens_per_s": round(B * T / s),
            "max_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shapes", nargs="+", default=["320x8"])
    ap.add_argument("--vocab", nargs="+", type=int, default=[4096])
    ap.add_argument("--seq", nargs="+", type=int, default=[512])
    ap.add_argument("--bf16", nargs="+", type=int, default=[0, 1])
    ap.add_argument("--compile", nargs="+", type=int, default=[0])
    ap.add_argument("--pointer", nargs="+", type=int, default=[1])
    ap.add_argument("--tokens", type=int, default=8192)
    ap.add_argument("--steps", type=int, default=5)
    ap.add_argument("--threads", type=int, default=None)
    a = ap.parse_args()
    if a.threads:
        torch.set_num_threads(a.threads)
    print(json.dumps({"host": platform.node(), "cpus": os.cpu_count(), "threads": torch.get_num_threads(),
                      "torch": torch.__version__}), flush=True)
    for sh in a.shapes:
        d, L = map(int, sh.split("x"))
        for V in a.vocab:
            for T in a.seq:
                for bf in a.bf16:
                    for c in a.compile:
                        for p in a.pointer:
                            print(json.dumps(run(d, L, V, T, a.tokens, bf, c, a.steps, pointer=bool(p))), flush=True)
