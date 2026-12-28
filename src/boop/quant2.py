"""Weight quantisation for Boop 2's browser export (and its TPU comparison).

Formats (all symmetric, zero point 0):
  f32    reference, unchanged
  int8r  int8 per output row, one float32 scale per row (scale = max|w| / 127)
  int4g  int4 in groups of 32 along the input dimension, one float16 scale per group
         (scale = max|w| / 7, values -7..7), two values per byte (low nibble first)

The export plan keeps norm scales in float32 and the tied embedding (which is also the output layer,
the most sensitive matrix) in int8r even in the int4 export.
"""

import numpy as np
import torch

GROUP = 32


def int8_rows(w):
    w = w.float()
    scale = w.abs().amax(dim=1).clamp(min=1e-12) / 127.0
    q = torch.round(w / scale[:, None]).clamp(-127, 127).to(torch.int8)
    return q, scale


def deq_int8_rows(q, scale):
    return q.float() * scale[:, None]


def int4_groups(w, group=GROUP):
    w = w.float()
    o, i = w.shape
    assert i % group == 0
    g = w.reshape(o, i // group, group)
    scale = (g.abs().amax(dim=2).clamp(min=1e-12) / 7.0).half()
    q = torch.round(g / scale.float()[:, :, None]).clamp(-7, 7).to(torch.int8).reshape(o, i)
    return q, scale


def deq_int4_groups(q, scale, group=GROUP):
    o, i = q.shape
    return (q.float().reshape(o, i // group, group) * scale.float()[:, :, None]).reshape(o, i)


def pack_int4(q):
    """int8 values in -7..7 -> uint8 bytes, low nibble = even index (two's complement nibbles)."""
    u = (q.to(torch.int16) & 0xF).to(torch.uint8).numpy().reshape(-1)
    return (u[0::2] | (u[1::2] << 4)).astype(np.uint8)


def unpack_int4(b, shape):
    lo = (b & 0xF).astype(np.int8)
    hi = (b >> 4).astype(np.int8)
    v = np.empty(b.size * 2, np.int8)
    v[0::2], v[1::2] = lo, hi
    v = np.where(v > 7, v - 16, v).astype(np.int8)
    return torch.from_numpy(v.reshape(shape))


MIXED_LAST = 11  # index of the last block of the 12-block Boop 2


def plan_for(name, tensor, fmt):
    """Which encoding a tensor gets in a given export format."""
    if tensor.dim() == 1 or fmt == "f32":
        return "f32"
    if fmt == "int8":
        return "int8r"
    if (
        fmt == "mixed8"
    ):  # int8 rows, with the tied embedding and the first and last blocks kept in float32
        return (
            "f32"
            if (name == "embed.weight" or name.startswith(("blocks.0.", f"blocks.{MIXED_LAST}.")))
            else "int8r"
        )
    if fmt == "int4":
        return "int8r" if name == "embed.weight" else "int4g"
    raise ValueError(fmt)


def quantised_state(state, fmt):
    """Dequantised copy of a state dict, as the browser would compute with it."""
    out = {}
    for k, v in state.items():
        p = plan_for(k, v, fmt)
        if p == "f32":
            out[k] = v.float().clone()
        elif p == "int8r":
            out[k] = deq_int8_rows(*int8_rows(v))
        else:
            out[k] = deq_int4_groups(*int4_groups(v))
    return out
