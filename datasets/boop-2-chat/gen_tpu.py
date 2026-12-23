"""Conversations for Boop written by a large open-weight model on Kaggle's free TPU (v5e-8).

The owner asked on 23 December 2026 for TPU time to be used for conversation generation (DIRECTIVE.md). The model is
Qwen3-32B (Apache 2.0), run by the small JAX implementation below with its weights spread over the eight chips.
Prompts and screening are the ones gen_open.py uses, and the output has the same shape, so build_chat.py --open-chat
reads it.

    python datasets/boop-2-chat/gen_tpu.py --out /kaggle/working --max-hours 3 --seed 201

The model is never shown evaluation prompts.
"""

import argparse
import hashlib
import json
import os
import random
import re
import sys
import time
import urllib.request
from functools import partial
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the Kaggle runner starts Python with -I
import gen_open as G  # noqa: E402

REPO, REVISION = "Qwen/Qwen3-32B", "9216db5781bf21249d130ec9da846c4624c16137"
EOS = (151645, 151643)  # <|im_end|>, <|endoftext|>
PAD = 151643
DTYPE = "bfloat16"  # of matmuls and the cache; the tests use float32 to compare with the reference exactly

VARIETY = ["The people are children.", "The people are grown-ups after work.", "The people are older and unhurried.",
           "The people write very short messages.", "The people are chatty and mention small details.",
           "The people are students.", "The people are at home on a quiet evening.", "The people are out and about.",
           "Make them cheerful.", "Make them a little worried.", "Make them curious.", "Make them tired.",
           "Use names of British places and things where it fits.", "Use unusual, specific examples rather than common ones.",
           "Each conversation must be about a clearly different aspect of the topic.", "Start each with a different word."]


def chat(system, user):
    return (f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n"
            "<|im_start|>assistant\n<think>\n\n</think>\n\n")


def request(rng, n):
    kind, topic, user = G.prompt(rng, n)
    user = user.replace(" /no_think", "")
    return kind, topic, f"{user} {rng.choice(VARIETY)}"


# ---------------------------------------------------------------- weights

def fetch(url, path, sha=None):
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(4):
            try:
                urllib.request.urlretrieve(url, path.with_suffix(".part"))
                os.replace(path.with_suffix(".part"), path)
                break
            except OSError as e:
                if attempt == 3:
                    raise
                print("download retry", attempt + 1, e, flush=True)
                time.sleep(30)
    if sha:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 24), b""):
                h.update(block)
        if h.hexdigest() != sha:
            raise SystemExit(f"{path.name} does not match its published SHA-256")
    return path


def read_safetensors(path):
    """name -> array, memory-mapped. bfloat16 comes back as ml_dtypes.bfloat16 without going through torch."""
    from ml_dtypes import bfloat16
    with open(path, "rb") as f:
        n = int.from_bytes(f.read(8), "little")
        header = json.loads(f.read(n))
    dtypes = {"BF16": bfloat16, "F32": np.float32, "F16": np.float16}
    out = {}
    for name, info in header.items():
        if name == "__metadata__":
            continue
        start, end = info["data_offsets"]
        dt = np.dtype(dtypes[info["dtype"]])
        raw = np.memmap(path, dtype=np.uint8, mode="r", offset=8 + n + start, shape=(end - start,))
        out[name] = raw.view(dt).reshape(info["shape"])
    return out


LAYER = {  # parameter -> (tensor name inside a layer, transpose to [in, out], axis split across chips)
    "norm1": ("input_layernorm.weight", False, None),
    "norm2": ("post_attention_layernorm.weight", False, None),
    "q": ("self_attn.q_proj.weight", True, 1), "k": ("self_attn.k_proj.weight", True, 1),
    "v": ("self_attn.v_proj.weight", True, 1), "o": ("self_attn.o_proj.weight", True, 0),
    "qn": ("self_attn.q_norm.weight", False, None), "kn": ("self_attn.k_norm.weight", False, None),
    "gate": ("mlp.gate_proj.weight", True, 1), "up": ("mlp.up_proj.weight", True, 1),
    "down": ("mlp.down_proj.weight", True, 0),
}
TOP = {"embed": ("model.embed_tokens.weight", False, 0), "norm": ("model.norm.weight", False, None),
       "head": ("lm_head.weight", True, 1)}


def load_weights(cfg, shard_paths, delete=False):
    """Host arrays, layers stacked. shard_paths is an iterable so that each file can be dropped once copied."""
    L = cfg["num_hidden_layers"]
    params, layers, seen = {}, {}, 0
    for path in shard_paths:
        for name, a in read_safetensors(path).items():
            m = re.match(r"model\.layers\.(\d+)\.(.+)", name)
            if m:
                i, rest = int(m.group(1)), m.group(2)
                key = next(k for k, v in LAYER.items() if v[0] == rest)
                a = a.T if LAYER[key][1] else a
                if key not in layers:
                    layers[key] = np.empty((L, *a.shape), a.dtype)
                layers[key][i] = a
            else:
                key = next(k for k, v in TOP.items() if v[0] == name)
                params[key] = np.array(a.T if TOP[key][1] else a)
            seen += 1
        if delete:
            os.unlink(path)
    want = L * len(LAYER) + len(TOP)
    if seen != want:
        raise SystemExit(f"loaded {seen} tensors, expected {want}")
    params["layers"] = layers
    return params


# ---------------------------------------------------------------- model

class Model:
    """Qwen3 (qk-normed, grouped-query, rotary) with a fixed-size key/value cache. Weights are split over every
    device along one mesh axis; activations are left for XLA to place."""

    def __init__(self, cfg, params):
        import jax
        from jax.sharding import Mesh, NamedSharding, PartitionSpec
        self.cfg = cfg
        self.mesh = Mesh(np.array(jax.devices()), ("chip",))
        nd = self.mesh.devices.size
        for what in ("num_key_value_heads", "intermediate_size", "vocab_size"):
            if cfg[what] % nd:
                raise SystemExit(f"{what} {cfg[what]} does not divide over {nd} devices")

        def place(a, axis, offset=0):
            spec = [None] * a.ndim
            if axis is not None:
                spec[axis + offset] = "chip"
            return jax.device_put(a, NamedSharding(self.mesh, PartitionSpec(*spec)))

        self.params = {k: place(params[k], TOP[k][2]) for k in TOP}
        self.params["layers"] = {k: place(v, LAYER[k][2], 1) for k, v in params["layers"].items()}
        self.cache_sharding = NamedSharding(self.mesh, PartitionSpec(None, None, None, "chip", None))
        self.replicated = NamedSharding(self.mesh, PartitionSpec())

    def empty_cache(self, batch, length):
        import jax
        import jax.numpy as jnp
        c = self.cfg
        shape = (c["num_hidden_layers"], batch, length, c["num_key_value_heads"], c["head_dim"])
        zeros = partial(jnp.zeros, shape, jnp.dtype(DTYPE))
        make = jax.jit(lambda: (zeros(), zeros()), out_shardings=(self.cache_sharding, self.cache_sharding))
        return make()


def forward(cfg, params, tokens, positions, cache, write, visible):
    """tokens [B, T]; positions [B, T]; cache (k, v) of shape [L, B, S, kv, hd]; the new keys and values are written
    at cache index `write` onwards; visible [B, T, S] marks the cache entries each new token may attend to."""
    import jax
    import jax.numpy as jnp
    B, T = tokens.shape
    nh, nkv, hd = cfg["num_attention_heads"], cfg["num_key_value_heads"], cfg["head_dim"]
    eps, group = cfg["rms_norm_eps"], nh // nkv
    bf = jnp.dtype(DTYPE)

    def rms(x, w):
        x = x.astype(jnp.float32)
        return (x * jax.lax.rsqrt(jnp.mean(x * x, -1, keepdims=True) + eps) * w.astype(jnp.float32)).astype(bf)

    freqs = positions[..., None].astype(jnp.float32) / (cfg["rope_theta"] ** (jnp.arange(0, hd, 2, dtype=jnp.float32) / hd))
    ang = jnp.concatenate([freqs, freqs], -1)  # [B, T, hd]
    cos, sin = jnp.cos(ang), jnp.sin(ang)

    def rotate(x):  # [B, T, kv, ..., hd]
        extra = (None,) * (x.ndim - 3)
        c, s = cos[(slice(None), slice(None), *extra, slice(None))], sin[(slice(None), slice(None), *extra, slice(None))]
        a, b = jnp.split(x, 2, -1)
        return (x.astype(jnp.float32) * c + jnp.concatenate([-b, a], -1).astype(jnp.float32) * s).astype(bf)

    def layer(x, inputs):
        p, k_cache, v_cache = inputs
        h = rms(x, p["norm1"])
        # query heads are grouped under their key/value head, so both are split along the same axis
        q = rms((h @ p["q"]).reshape(B, T, nkv, group, hd), p["qn"])
        k = rms((h @ p["k"]).reshape(B, T, nkv, hd), p["kn"])
        v = (h @ p["v"]).astype(bf).reshape(B, T, nkv, hd)
        q, k = rotate(q), rotate(k)
        k_cache = jax.lax.dynamic_update_slice(k_cache, k, (0, write, 0, 0))
        v_cache = jax.lax.dynamic_update_slice(v_cache, v, (0, write, 0, 0))
        scores = jnp.einsum("btgqd,bsgd->bgqts", q, k_cache, preferred_element_type=jnp.float32) / hd ** 0.5
        scores = jnp.where(visible[:, None, None, :, :], scores, -1e30)
        att = jax.nn.softmax(scores, -1).astype(bf)
        out = jnp.einsum("bgqts,bsgd->btgqd", att, v_cache, preferred_element_type=jnp.float32)
        x = x + out.reshape(B, T, nh * hd).astype(bf) @ p["o"]
        h = rms(x, p["norm2"])
        x = x + (jax.nn.silu((h @ p["gate"]).astype(jnp.float32)).astype(bf) * (h @ p["up"])) @ p["down"]
        return x, (k_cache, v_cache)

    x = jnp.take(params["embed"], tokens, axis=0)
    x, cache = jax.lax.scan(layer, x, (params["layers"], cache[0], cache[1]))
    return rms(x, params["norm"]), cache


def logits_of(params, h):
    import jax.numpy as jnp
    return jnp.matmul(h, params["head"], preferred_element_type=jnp.float32)


def sample(key, logits, temperature, top_p, top_k):
    import jax
    import jax.numpy as jnp
    if temperature <= 0:
        return jnp.argmax(logits, -1)
    values, ids = jax.lax.top_k(logits, top_k)
    probs = jax.nn.softmax(values / temperature, -1)
    keep = jnp.cumsum(probs, -1) - probs < top_p  # the token that crosses top_p stays
    picked = jax.random.categorical(key, jnp.where(keep, jnp.log(probs + 1e-20), -1e30), -1)
    return jnp.take_along_axis(ids, picked[:, None], -1)[:, 0]


def make_generate(model, prompt_len, max_new, temperature, top_p, top_k, chunk=32):
    """generate(tokens [B, prompt_len] left-padded, seed) -> [B, n] new token ids, PAD after the end."""
    import jax
    import jax.numpy as jnp
    cfg, length = model.cfg, prompt_len + max_new
    top_k = min(top_k, cfg["vocab_size"])

    @partial(jax.jit, donate_argnums=(1,))  # the cache is updated in place, not held twice
    def prefill(params, cache, tokens, mask, key):
        B = tokens.shape[0]
        positions = jnp.maximum(jnp.cumsum(mask, -1) - 1, 0)
        causal = jnp.arange(length)[None, :] <= jnp.arange(prompt_len)[:, None]  # [T, S]
        padded = jnp.concatenate([mask, jnp.ones((B, max_new), bool)], 1)
        visible = causal[None] & padded[:, None, :]
        h, cache = forward(cfg, params, tokens, positions, cache, 0, visible)
        first = sample(key, logits_of(params, h[:, -1]), temperature, top_p, top_k)
        return cache, first, mask.sum(-1), padded

    @partial(jax.jit, donate_argnums=(1,))
    def decode(params, cache, token, count, padded, done, key, start):
        def step(carry, i):
            cache, token, count, done, key = carry
            write = start + i
            key, sub = jax.random.split(key)
            visible = (padded & (jnp.arange(length)[None, :] <= write))[:, None, :]
            h, cache = forward(cfg, params, token[:, None], count[:, None], cache, write, visible)
            nxt = sample(sub, logits_of(params, h[:, 0]), temperature, top_p, top_k)
            nxt = jnp.where(done, PAD, nxt)
            done = done | jnp.isin(nxt, jnp.array(EOS))
            return (cache, nxt, count + 1, done, key), nxt
        (cache, token, count, done, key), out = jax.lax.scan(step, (cache, token, count, done, key), jnp.arange(chunk))
        return cache, token, count, done, key, out.T

    def generate(tokens, seed):
        B = tokens.shape[0]
        mask = tokens != PAD
        key, first_key = jax.random.split(jax.random.PRNGKey(seed))
        cache = model.empty_cache(B, length)
        cache, token, count, padded = prefill(model.params, cache, jnp.asarray(tokens), jnp.asarray(mask), first_key)
        done = jnp.isin(token, jnp.array(EOS))
        out = [np.asarray(token)[:, None]]
        start = prompt_len
        while start + chunk <= length and not bool(np.all(np.asarray(done))):
            cache, token, count, done, key, new = decode(model.params, cache, token, count, padded, done, key, start)
            out.append(np.asarray(new))
            start += chunk
        return np.concatenate(out, 1)

    return generate


def left_pad(rows, length):
    out = np.full((len(rows), length), PAD, np.int32)
    for i, r in enumerate(rows):
        if len(r) > length:
            raise SystemExit(f"a prompt is {len(r)} tokens, over the {length} allowed")
        out[i, length - len(r):] = r
    return out


def cut(ids):
    """The ids up to the first end token."""
    for i, t in enumerate(ids):
        if t in EOS:
            return list(ids[:i])
    return list(ids)


# ---------------------------------------------------------------- run

def download_model(a):
    """config, tokeniser and a generator of verified weight shards."""
    base = f"https://huggingface.co/{REPO}/resolve/{REVISION}/"
    d = Path(a.model_dir)
    cfg = json.loads(fetch(base + "config.json", d / "config.json").read_text())
    tok = fetch(base + "tokenizer.json", d / "tokenizer.json")
    api = f"https://huggingface.co/api/models/{REPO}/revision/{REVISION}?blobs=true"
    files = json.loads(fetch(api, d / "files.json").read_text())["siblings"]
    shards = sorted((f["rfilename"], f["lfs"]["sha256"]) for f in files if f["rfilename"].endswith(".safetensors"))

    def paths():
        for name, sha in shards:
            yield fetch(base + name, d / name, sha)
            print("loaded", name, flush=True)
    return cfg, tok, paths()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=201)
    ap.add_argument("--max-hours", type=float, default=3.0)
    ap.add_argument("--target", type=int, default=150000, help="stop after this many kept conversations")
    ap.add_argument("--per-call", type=int, default=6)
    ap.add_argument("--batch", type=int, default=96)
    ap.add_argument("--prompt-len", type=int, default=288)  # prompts run to about 265 tokens
    ap.add_argument("--max-new", type=int, default=704)
    ap.add_argument("--temperature", type=float, default=0.85)
    ap.add_argument("--model-dir", default="/tmp/boop-tpu-model")
    ap.add_argument("--allow-cpu", action="store_true", help="for tests with a tiny local model")
    a = ap.parse_args(argv)
    t0 = time.time()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in ("TPU_PROCESS_ADDRESSES", "CLOUD_TPU_TASK_ID"):  # preset on Kaggle for multi-host jobs
        os.environ.pop(name, None)
    import jax
    from tokenizers import Tokenizer
    devices = jax.devices()
    print("devices", len(devices), devices[0].platform, flush=True)
    if devices[0].platform != "tpu" and not a.allow_cpu:
        raise SystemExit("no TPU: this run is for Kaggle's TPU")

    cfg, tok_path, shards = download_model(a)
    tok = Tokenizer.from_file(str(tok_path))
    params = load_weights(cfg, shards, delete=not a.allow_cpu)
    model = Model(cfg, params)
    del params
    print(f"model ready after {time.time() - t0:.0f} s", flush=True)
    generate = make_generate(model, a.prompt_len, a.max_new, a.temperature, 0.95, 64)

    rng, keeper, tokens, batches, batch = random.Random(a.seed), G.Keeper(), 0, 0, a.batch
    gen_start = None

    def stats():
        since = time.time() - (gen_start or time.time())
        return {"batches": batches, "batch": batch, "completion_tokens": tokens,
                "tokens_per_s": round(tokens / max(1.0, since), 1), "stats": dict(keeper.stats), "seed": a.seed,
                "model": {"repo": REPO, "revision": REVISION, "licence": "Apache-2.0"},
                "elapsed_s": round(time.time() - t0)}

    with open(out / "open.jsonl", "a", encoding="utf-8") as f:
        while keeper.stats["kept"] < a.target and time.time() - t0 < a.max_hours * 3600:
            reqs = [request(rng, a.per_call) for _ in range(batch)]
            rows = left_pad([tok.encode(chat(G.SYSTEM, u), add_special_tokens=False).ids for _, _, u in reqs],
                            a.prompt_len)
            try:
                new = generate(rows, a.seed * 1_000_003 + batches)
            except Exception as e:  # noqa: BLE001
                if "RESOURCE_EXHAUSTED" not in str(e) or batch <= 8:
                    raise
                batch //= 2
                print("out of memory; batch is now", batch, flush=True)
                continue
            batches += 1
            gen_start = gen_start or time.time()
            for (kind, topic, _), ids in zip(reqs, new):
                ids = cut(ids.tolist())
                tokens += len(ids)
                for line in G.conversations(tok.decode(ids, skip_special_tokens=True)):
                    turns = keeper.take(line, 4 if kind in G.MULTI else 2)
                    if turns:
                        f.write(json.dumps({"turns": turns, "kind": kind, "topic": topic}, ensure_ascii=False) + "\n")
            f.flush()
            st = stats()
            (out / "open-stats.json").write_text(json.dumps(st, indent=1))
            print(json.dumps({k: st[k] for k in ("batches", "tokens_per_s", "stats", "elapsed_s")}), flush=True)
    st = stats()
    (out / "open-stats.json").write_text(json.dumps(st, indent=1))
    print("done", json.dumps(st["stats"]), flush=True)


if __name__ == "__main__":
    main()
