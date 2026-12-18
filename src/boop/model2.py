"""Boop 2: a dense causal decoder (frozen design, see models/boop-2/architecture.md).

12 blocks, width 768, 12 heads of 64, standard multi-head attention with rotary positions,
pre-RMSNorm with two learned scales per block and a final norm, SwiGLU feed-forward (2,048), no
biases, tied input/output embeddings, no copy head.

    20,480 x 768 + 12 x (4 x 768^2 + 3 x 768 x 2,048 + 2 x 768) + 768 = 100,682,496 parameters

Packed training rows hold several independent documents or chats. `seg` gives each token's segment
(0 = padding); attention never crosses a segment and positions restart at 0 in each segment, so a
packed row computes exactly what each document would on its own.
"""

import math
from dataclasses import asdict, dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F


@dataclass(frozen=True)
class Config:
    vocab: int = 20480
    width: int = 768
    layers: int = 12
    heads: int = 12
    head_dim: int = 64
    ffn: int = 2048
    context: int = 1024
    rope_theta: float = 10000.0
    norm_eps: float = 1e-5

    def to_dict(self):
        return asdict(self)


EXPECTED_PARAMETERS = 100_682_496


def expected_parameters(c):
    return (
        c.vocab * c.width
        + c.layers * (4 * c.width**2 + 3 * c.width * c.ffn + 2 * c.width)
        + c.width
    )


class RMSNorm(nn.Module):
    def __init__(self, n, eps):
        super().__init__()
        self.weight = nn.Parameter(torch.ones(n))
        self.eps = eps

    def forward(self, x):
        xf = x.float()
        y = xf * torch.rsqrt(xf.pow(2).mean(-1, keepdim=True) + self.eps)
        return (y * self.weight.float()).to(x.dtype)


def rope_tables(positions, head_dim, theta):
    """cos/sin of shape [..., T, head_dim/2] for integer positions [..., T]."""
    inv = 1.0 / (
        theta
        ** (torch.arange(0, head_dim, 2, device=positions.device, dtype=torch.float32) / head_dim)
    )
    ang = positions.float()[..., None] * inv
    return ang.cos(), ang.sin()


def apply_rope(x, cos, sin):
    # x: [B, H, T, D]; rotate pairs (even, odd) as interleaved halves: first half / second half.
    d = x.shape[-1] // 2
    x1, x2 = x[..., :d].float(), x[..., d:].float()
    c, s = cos[:, None], sin[:, None]
    return torch.cat([x1 * c - x2 * s, x1 * s + x2 * c], dim=-1).to(x.dtype)


class Block(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.c = c
        self.attn_norm = RMSNorm(c.width, c.norm_eps)
        self.wq = nn.Linear(c.width, c.heads * c.head_dim, bias=False)
        self.wk = nn.Linear(c.width, c.heads * c.head_dim, bias=False)
        self.wv = nn.Linear(c.width, c.heads * c.head_dim, bias=False)
        self.wo = nn.Linear(c.heads * c.head_dim, c.width, bias=False)
        self.ffn_norm = RMSNorm(c.width, c.norm_eps)
        self.w1 = nn.Linear(c.width, c.ffn, bias=False)
        self.w3 = nn.Linear(c.width, c.ffn, bias=False)
        self.w2 = nn.Linear(c.ffn, c.width, bias=False)

    def attention(self, x, cos, sin, mask, attn_fn, cache=None):
        B, T, _ = x.shape
        H, D = self.c.heads, self.c.head_dim
        q = self.wq(x).view(B, T, H, D).transpose(1, 2)
        k = self.wk(x).view(B, T, H, D).transpose(1, 2)
        v = self.wv(x).view(B, T, H, D).transpose(1, 2)
        q, k = apply_rope(q, cos, sin), apply_rope(k, cos, sin)
        if cache is not None:
            k = torch.cat([cache[0], k], dim=2)
            v = torch.cat([cache[1], v], dim=2)
            cache = (k, v)
        y = attn_fn(q, k, v, mask)
        return self.wo(y.transpose(1, 2).reshape(B, T, H * D)), cache

    def forward(self, x, cos, sin, mask, attn_fn, cache=None):
        a, cache = self.attention(self.attn_norm(x), cos, sin, mask, attn_fn, cache)
        x = x + a
        h = self.ffn_norm(x)
        x = x + self.w2(F.silu(self.w1(h)) * self.w3(h))
        return x, cache


def sdpa_attention(q, k, v, mask):
    """mask: bool [B, 1, Tq, Tk], True where attention is allowed."""
    return F.scaled_dot_product_attention(q, k, v, attn_mask=mask)


def segment_mask(seg_q, seg_k=None, offset=0):
    """Causal, same-segment, non-padding mask from segment ids [B, T]."""
    seg_k = seg_q if seg_k is None else seg_k
    Tq, Tk = seg_q.shape[1], seg_k.shape[1]
    qi = torch.arange(Tq, device=seg_q.device)[:, None] + offset
    ki = torch.arange(Tk, device=seg_q.device)[None, :]
    causal = ki <= qi
    same = seg_q[:, :, None] == seg_k[:, None, :]
    real = (seg_k != 0)[:, None, :]
    m = causal[None] & same & real
    # Padding queries attend to themselves only, so softmax never sees an all-masked row.
    eye = (qi == ki)[None] & (seg_q == 0)[:, :, None]
    return (m | eye)[:, None]


class Boop2(nn.Module):
    def __init__(self, c=Config()):
        super().__init__()
        self.c = c
        self.embed = nn.Embedding(c.vocab, c.width)
        self.blocks = nn.ModuleList(Block(c) for _ in range(c.layers))
        self.norm = RMSNorm(c.width, c.norm_eps)
        self.attn_fn = sdpa_attention
        self.reset_parameters()

    def reset_parameters(self, seed=None):
        g = None
        if seed is not None:
            g = torch.Generator().manual_seed(seed)
        std = 0.02
        for name, p in self.named_parameters():
            if p.dim() == 1:
                with torch.no_grad():
                    p.fill_(1.0)
                continue
            s = (
                std / math.sqrt(2 * self.c.layers)
                if name.endswith(("wo.weight", "w2.weight"))
                else std
            )
            with torch.no_grad():
                p.copy_(torch.randn(p.shape, generator=g) * s)

    def count_parameters(self):
        seen, n = set(), 0
        for p in self.parameters():
            if id(p) not in seen and p.requires_grad:
                seen.add(id(p))
                n += p.numel()
        return n

    def hidden(self, ids, pos, seg, caches=None, mask=None):
        x = self.embed(ids)
        cos, sin = rope_tables(pos, self.c.head_dim, self.c.rope_theta)
        if mask is None:
            mask = segment_mask(seg)
        new = []
        for i, b in enumerate(self.blocks):
            x, cache = b(x, cos, sin, mask, self.attn_fn, None if caches is None else caches[i])
            new.append(cache)
        return self.norm(x), new

    def logits(self, h):
        return F.linear(h, self.embed.weight)  # tied output layer

    def forward(self, ids, pos, seg):
        h, _ = self.hidden(ids, pos, seg)
        return self.logits(h)


def positions_from_segments(seg):
    """Position of each token within its segment (numpy or torch, [B, T])."""
    import numpy as np

    seg = np.asarray(seg)
    B, T = seg.shape
    idx = np.broadcast_to(np.arange(T), (B, T))
    start = np.zeros((B, T), dtype=np.int64)
    change = np.ones((B, T), dtype=bool)
    change[:, 1:] = seg[:, 1:] != seg[:, :-1]
    start = np.where(change, idx, 0)
    start = np.maximum.accumulate(start, axis=1)
    return (idx - start).astype(np.int32)


def assert_design(model):
    c = model.c
    assert (c.layers, c.width, c.heads, c.head_dim, c.ffn, c.vocab) == (
        12,
        768,
        12,
        64,
        2048,
        20480,
    ), c
    n = model.count_parameters()
    assert n == expected_parameters(c) == EXPECTED_PARAMETERS, (n, expected_parameters(c))
    assert model.logits.__func__ is Boop2.logits and model.embed.weight is not None
    for name, p in model.named_parameters():
        assert not name.endswith("bias"), name
    return n
