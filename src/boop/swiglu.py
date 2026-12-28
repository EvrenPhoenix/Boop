"""Boop-1.7. Rotary decoder with RMSNorm, SwiGLU feed-forward, no biases and a causal copy head.

Differences from Boop-1.5/1.6 (`rotary.py`), which this module leaves untouched:

* RMSNorm instead of LayerNorm, and no bias terms in the attention or feed-forward layers;
* a SwiGLU feed-forward layer (`silu(x W1) * (x W3)` then W2) instead of GELU;
* a configurable pointer (copy) head width and strength instead of the fixed 64/16;
* byte-level BPE vocabularies, so the vocabulary size is a configuration value like any other.

The rotary embedding and the pointer head work exactly as in Boop-1.5: rotate-half rotary angles on
queries and keys, and a learned gate that adds softmax(q k / sqrt(width)) mass to the logits of the
token ids that appear earlier in the context. Nothing is routed by string matching.
"""

import math
from dataclasses import dataclass

import torch
from torch import nn
from torch.nn import functional as F

ARCHITECTURE = "rotary-swiglu-pointer"


@dataclass
class SwiGLUConfig:
    vocab_size: int = 4096
    block_size: int = 1024
    n_layer: int = 8
    n_head: int = 5
    n_embd: int = 320
    ff_hidden: int = 864
    pointer_width: int = 64
    pointer_strength: float = 16.0
    rope_base: float = 10000.0
    norm_eps: float = 1e-5
    dropout: float = 0.0
    architecture: str = ARCHITECTURE


class RMSNorm(nn.Module):
    def __init__(self, dim, eps):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x):
        xf = x.float()
        return (xf * torch.rsqrt(xf.pow(2).mean(-1, keepdim=True) + self.eps)).type_as(
            x
        ) * self.weight


def rope_tables(block_size, width, base):
    angles = torch.outer(
        torch.arange(block_size, dtype=torch.float32),
        base ** (-torch.arange(0, width, 2, dtype=torch.float32) / width),
    )
    return angles.cos(), angles.sin()


class Attention(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.n_head = cfg.n_head
        self.qkv = nn.Linear(cfg.n_embd, 3 * cfg.n_embd, bias=False)
        self.proj = nn.Linear(cfg.n_embd, cfg.n_embd, bias=False)
        self.dropout = cfg.dropout
        cos, sin = rope_tables(cfg.block_size, cfg.n_embd // cfg.n_head, cfg.rope_base)
        self.register_buffer("cos", cos, persistent=False)
        self.register_buffer("sin", sin, persistent=False)

    def rotate(self, x):
        a, b = x.chunk(2, dim=-1)
        c, s = self.cos[: x.size(2)].to(x.dtype), self.sin[: x.size(2)].to(x.dtype)
        return torch.cat((a * c - b * s, b * c + a * s), dim=-1)

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv(x).view(B, T, 3, self.n_head, -1).permute(2, 0, 3, 1, 4)
        y = F.scaled_dot_product_attention(
            self.rotate(q),
            self.rotate(k),
            v,
            is_causal=True,
            dropout_p=self.dropout if self.training else 0.0,
        )
        return self.proj(y.transpose(1, 2).reshape(B, T, C))


class SwiGLU(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.w1 = nn.Linear(cfg.n_embd, cfg.ff_hidden, bias=False)
        self.w3 = nn.Linear(cfg.n_embd, cfg.ff_hidden, bias=False)
        self.w2 = nn.Linear(cfg.ff_hidden, cfg.n_embd, bias=False)

    def forward(self, x):
        return self.w2(F.silu(self.w1(x)) * self.w3(x))


class Block(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.norm1 = RMSNorm(cfg.n_embd, cfg.norm_eps)
        self.attn = Attention(cfg)
        self.norm2 = RMSNorm(cfg.n_embd, cfg.norm_eps)
        self.ff = SwiGLU(cfg)
        self.drop = nn.Dropout(cfg.dropout)

    def forward(self, x):
        x = x + self.drop(self.attn(self.norm1(x)))
        return x + self.drop(self.ff(self.norm2(x)))


class SwiGLUBoop(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.n_embd)
        self.drop = nn.Dropout(cfg.dropout)
        self.blocks = nn.ModuleList(Block(cfg) for _ in range(cfg.n_layer))
        self.norm_f = RMSNorm(cfg.n_embd, cfg.norm_eps)
        self.lm_head = nn.Linear(cfg.n_embd, cfg.vocab_size, bias=False)
        self.lm_head.weight = self.tok_emb.weight
        self.pointer = nn.Linear(cfg.n_embd, 2 * cfg.pointer_width + 1)
        for name, p in self.named_parameters():
            if p.dim() == 2:
                std = (
                    0.02 / math.sqrt(2 * cfg.n_layer)
                    if name.endswith(("proj.weight", "w2.weight"))
                    else 0.02
                )
                nn.init.normal_(p, mean=0.0, std=std)
        nn.init.zeros_(self.pointer.bias)
        nn.init.constant_(self.pointer.bias[-1:], -2.0)

    def num_params(self):
        """Trainable parameters, counting the tied embedding once."""
        return sum(p.numel() for p in self.parameters())

    def hidden(self, idx):
        if idx.size(1) > self.cfg.block_size:
            raise ValueError("Context window exceeded")
        x = self.drop(self.tok_emb(idx))
        for block in self.blocks:
            x = block(x)
        return self.norm_f(x)

    def pointer_logits(self, h, idx, logits):
        B, T = idx.shape
        w = self.cfg.pointer_width
        q, k, gate = self.pointer(h).split([w, w, 1], dim=-1)
        scores = (q @ k.transpose(-2, -1)) / math.sqrt(w)
        causal = torch.ones(T, T, dtype=torch.bool, device=idx.device).triu(1)
        probs = scores.float().masked_fill(causal, -torch.inf).softmax(-1)
        add = self.cfg.pointer_strength * gate.float().sigmoid() * probs
        return logits.float().scatter_add(2, idx[:, None, :].expand(B, T, T), add)

    def forward(self, idx, targets=None, loss_mask=None):
        h = self.hidden(idx)
        logits = self.pointer_logits(h, idx, self.lm_head(h))
        loss = None
        if targets is not None:
            per = F.cross_entropy(logits.flatten(0, 1), targets.flatten(), reduction="none")
            if loss_mask is None:
                loss = per.mean()
            else:
                m = loss_mask.flatten().float()
                loss = (per * m).sum() / m.sum().clamp(min=1)
        return logits, loss
