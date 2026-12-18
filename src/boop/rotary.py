"""Boop-1.5. Rotary decoder with a causal pointer over the input tokens."""

import math
from dataclasses import dataclass

import torch
from torch import nn
from torch.nn import functional as F

from .model import Boop, BoopConfig, CausalSelfAttention, Block


@dataclass
class RotaryConfig(BoopConfig):
    vocab_size: int = 1024
    block_size: int = 512
    n_layer: int = 6
    n_head: int = 8
    n_embd: int = 256
    dropout: float = 0.0
    architecture: str = "rotary-pointer"


class RotaryAttention(CausalSelfAttention):
    def __init__(self, cfg):
        super().__init__(cfg)
        width = cfg.n_embd // cfg.n_head
        angles = torch.outer(
            torch.arange(cfg.block_size), 10000 ** (-torch.arange(0, width, 2) / width)
        )
        self.register_buffer("cos", angles.cos(), persistent=False)
        self.register_buffer("sin", angles.sin(), persistent=False)

    def rotate(self, x):
        a, b = x.chunk(2, dim=-1)
        c, s = self.cos[: x.size(2)], self.sin[: x.size(2)]
        return torch.cat((a * c - b * s, b * c + a * s), dim=-1)

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv(x).view(B, T, 3, self.n_head, -1).permute(2, 0, 3, 1, 4)
        y = F.scaled_dot_product_attention(self.rotate(q), self.rotate(k), v, is_causal=True)
        return self.proj(y.transpose(1, 2).reshape(B, T, C))


class RotaryBoop(Boop):
    def __init__(self, cfg):
        nn.Module.__init__(self)
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.n_embd)
        self.blocks = nn.ModuleList(Block(cfg) for _ in range(cfg.n_layer))
        for block in self.blocks:
            block.attn = RotaryAttention(cfg)
        self.ln_f = nn.LayerNorm(cfg.n_embd)
        self.lm_head = nn.Linear(cfg.n_embd, cfg.vocab_size, bias=False)
        self.lm_head.weight = self.tok_emb.weight
        self.pointer = nn.Linear(cfg.n_embd, 129)
        self.register_buffer(
            "mask",
            torch.ones(cfg.block_size, cfg.block_size, dtype=torch.bool).triu(1),
            persistent=False,
        )
        self.apply(self._init_weights)
        for name, p in self.named_parameters():
            if name.endswith("proj.weight"):
                nn.init.normal_(p, std=0.02 / math.sqrt(2 * cfg.n_layer))
        nn.init.constant_(self.pointer.bias[-1:], -2.0)

    def forward(self, idx, targets=None):
        B, T = idx.shape
        if T > self.cfg.block_size:
            raise ValueError("Context window exceeded")
        x = self.tok_emb(idx)
        for block in self.blocks:
            x = block(x)
        h = self.ln_f(x)
        logits = self.lm_head(h)
        # Add learned evidence for individual tokens in the prefix. Equal ids
        # share their probability mass. No string matching or task routing.
        q, k, gate = self.pointer(h).split([64, 64, 1], dim=-1)
        scores = (q @ k.transpose(-2, -1)) / 8
        probs = scores.masked_fill(self.mask[:T, :T], -torch.inf).softmax(-1)
        logits.scatter_add_(2, idx[:, None, :].expand(B, T, T), 16 * gate.sigmoid() * probs)
        loss = None
        if targets is not None:
            loss = F.cross_entropy(logits.flatten(0, 1), targets.flatten())
        return logits, loss
