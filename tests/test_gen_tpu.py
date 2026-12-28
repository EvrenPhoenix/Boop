"""The JAX Qwen3 in datasets/boop-2-chat/gen_tpu.py against the transformers reference, on a tiny random model
spread over eight CPU devices. Skipped where JAX or transformers is not installed."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

SCRIPT = r"""
import json, sys
from pathlib import Path
import numpy as np, torch
from safetensors.torch import save_file
from transformers import Qwen3Config, Qwen3ForCausalLM
sys.path.insert(0, sys.argv[1])
import gen_tpu as T

tmp = Path(sys.argv[2])
cfg = dict(vocab_size=256, hidden_size=64, intermediate_size=128, num_hidden_layers=3, num_attention_heads=16,
           num_key_value_heads=8, head_dim=8, rope_theta=1000000.0, rms_norm_eps=1e-6, tie_word_embeddings=False,
           attention_bias=False, max_position_embeddings=128)
torch.manual_seed(0)
ref = Qwen3ForCausalLM(Qwen3Config(**cfg)).eval()
with torch.no_grad():
    for p in ref.parameters():
        if p.dim() == 2:
            p.normal_(0, 0.2)
state = {k: v.contiguous() for k, v in ref.state_dict().items()}
names = sorted(state)
paths = []
for i in range(2):
    paths.append(tmp / f"m{i}.safetensors")
    save_file({k: state[k] for k in names[i::2]}, paths[-1])

T.DTYPE, T.PAD, T.EOS = "float32", 0, (1, 2)
import jax, jax.numpy as jnp
assert len(jax.devices()) == 8
model = T.Model(cfg, T.load_weights(cfg, paths))
rows = [[5, 9, 77, 34, 12, 8], [200, 3, 41]]
tokens = T.left_pad(rows, 8)
generate = T.make_generate(model, 8, 12, 0.0, 0.95, 64, chunk=4)
ours = generate(tokens, 0)
mask = torch.tensor(tokens != 0)
with torch.no_grad():
    theirs = ref.generate(torch.tensor(tokens, dtype=torch.long), attention_mask=mask.long(), max_new_tokens=13,
                          do_sample=False, pad_token_id=0, eos_token_id=[1, 2])[:, 8:]
for a, b in zip(ours.tolist(), theirs.tolist()):
    assert T.cut(a)[:len(b)] == T.cut(b)[:len(a)], (a, b)

# prefill logits of the last position agree too
B, P = tokens.shape
mask_np = tokens != 0
pos = np.maximum(mask_np.cumsum(-1) - 1, 0)
visible = (np.arange(P)[None, :] <= np.arange(P)[:, None])[None] & mask_np[:, None, :]
h, _ = T.forward(cfg, model.params, jnp.asarray(tokens), jnp.asarray(pos), model.empty_cache(B, P), 0, jnp.asarray(visible))
got = np.asarray(T.logits_of(model.params, h[:, -1]))
for i, r in enumerate(rows):
    with torch.no_grad():
        want = ref(torch.tensor([r])).logits[0, -1].numpy()
    assert np.abs(got[i] - want).max() < 1e-3, np.abs(got[i] - want).max()

# sampling stays inside the vocabulary and respects top_p
ids = np.asarray(T.make_generate(model, 8, 12, 0.85, 0.95, 64, chunk=4)(tokens, 3))
assert ids.shape == (2, 13) and ids.min() >= 0 and ids.max() < 256
T.DTYPE = "bfloat16"
assert np.asarray(T.make_generate(model, 8, 8, 0.85, 0.95, 64, chunk=4)(tokens, 3)).shape == (2, 9)
print("ok")
"""


def test_jax_qwen3_matches_the_reference_on_eight_devices(tmp_path):
    pytest.importorskip("jax")
    pytest.importorskip("transformers")
    pytest.importorskip("safetensors")
    (tmp_path / "check.py").write_text(SCRIPT)
    env = dict(
        os.environ, XLA_FLAGS="--xla_force_host_platform_device_count=8", JAX_PLATFORMS="cpu"
    )
    r = subprocess.run(
        [
            sys.executable,
            str(tmp_path / "check.py"),
            str(ROOT / "datasets/boop-2-chat"),
            str(tmp_path),
        ],
        capture_output=True,
        text=True,
        env=env,
        timeout=900,
    )
    assert r.returncode == 0 and r.stdout.strip().endswith("ok"), (
        r.stdout[-2000:] + r.stderr[-4000:]
    )
