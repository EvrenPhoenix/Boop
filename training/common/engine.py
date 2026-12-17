"""The device-independent part of a training replica: model, optimiser, loss, update and state.

A back-end subclasses Engine and fills in four hooks:

    autocast()          context manager for the half-precision forward pass
    attention_mask(seg) what the model's attention function receives (a bool mask, or segment ids)
    reduce_gradients()  average gradients across replicas in place (and unscale them, if scaled)
    accept(norm)        decide whether to apply this update (float16 overflow handling); default yes

Everything else (loss normalisation, clipping, AdamW, checkpoint state) is shared, so a checkpoint
written by one back-end loads in another: tensors are saved on the CPU under parameter names.
"""

import numpy as np

from training.common import config as C
from training.common.optim import AdamW


class _null:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Engine:
    loss_multiplier = 1.0  # back-ends with loss scaling override this

    def __init__(self, x, plan):
        import torch
        from boop import model2
        self.torch, self.x, self.plan = torch, x, plan
        torch.manual_seed(plan["model"]["init_seed"])
        self.model = model2.Boop2(C.model_config(plan))
        self.model.reset_parameters(seed=plan["model"]["init_seed"])
        self.n_params = check_design(self.model, plan)
        self.model.to(x.device)
        self.attn = "sdpa"
        self.model.attn_fn = model2.sdpa_attention
        o = plan["optimizer"]
        self.opt = AdamW(self.model, tuple(o["betas"]), o["eps"], o["weight_decay"])
        for p in self.model.parameters():
            p.grad = torch.zeros_like(p)
        self.clip = o["clip_global_norm"]

    # ----- hooks
    def autocast(self):
        return _null()

    def attention_mask(self, seg):
        from boop.model2 import segment_mask
        return segment_mask(seg)

    def reduce_gradients(self):
        raise NotImplementedError

    def accept(self, norm):
        return True

    def extra_state(self):
        return {}

    def log_extras(self):
        """Extra fields for each training log row (e.g. the loss scale)."""
        return {}

    def report_extras(self):
        """Extra fields for the session report."""
        return {}

    def load_extra_state(self, st):
        pass

    # ----- shared
    def to_dev(self, b):
        t = self.torch
        return {k: t.from_numpy(np.ascontiguousarray(v)).to(self.x.device) for k, v in b.items() if isinstance(v, np.ndarray)}

    def forward_loss(self, b, autocast=True):
        """(weighted loss sum, raw nats over valid targets, logits dtype). Weights already carry the
        global normalisation world / global_valid_targets (see training/common/data.py)."""
        t = self.torch
        F = t.nn.functional
        with (self.autocast() if autocast else _null()):
            h, _ = self.model.hidden(b["ids"].long(), b["pos"], b["seg"], mask=self.attention_mask(b["seg"]))
            logits = self.model.logits(h)
        ce = F.cross_entropy(logits.float().reshape(-1, logits.shape[-1]), b["tgt"].reshape(-1), reduction="none")
        w = b["w"].reshape(-1)
        return (ce * w).sum(), (ce * (w > 0)).sum(), logits.dtype

    def micro(self, b, autocast=True):
        loss, raw, _ = self.forward_loss(b, autocast)
        (loss * self.loss_multiplier if autocast else loss).backward()  # backward outside autocast
        return loss.detach(), raw.detach()

    def grad_norm(self):
        t = self.torch
        return t.sqrt(sum((p.grad.float() ** 2).sum() for p in self.model.parameters()))

    def zero_grad(self):
        for p in self.model.parameters():
            p.grad.zero_()

    def update(self, lr):
        """Average gradients, clip to the global norm, AdamW step, zero gradients. Returns the norm
        (a device tensor; zero when the back-end rejected the update)."""
        t = self.torch
        self.reduce_gradients()
        norm = self.grad_norm()
        if not self.accept(norm):
            self.zero_grad()
            return t.zeros((), device=self.x.device)
        coef = t.clamp(self.clip / (norm + 1e-6), max=1.0)
        for p in self.model.parameters():
            p.grad.mul_(coef)
        hp = t.tensor(self.opt.hyper(lr), dtype=t.float32).to(self.x.device)
        self.opt.step(hp)
        self.zero_grad()
        return norm

    def checksum(self):
        t = self.torch
        with t.no_grad():
            s = sum(p.float().sum() for p in self.model.parameters())
            a = sum(p.float().abs().sum() for p in self.model.parameters())
        return t.stack([s, a])

    def state(self, progress, fingerprints, rng_by_rank):
        return {"model": {k: v.cpu() for k, v in self.model.state_dict().items()},
                "optimizer": self.opt.state_dict(), "progress": progress, "fingerprints": fingerprints,
                "rng": rng_by_rank, "backend": type(self).__name__, **self.extra_state()}

    def load(self, st):
        """Full resume: weights, optimiser moments and step count, plus back-end extras if present."""
        self.model.load_state_dict({k: v.to(self.x.device) for k, v in st["model"].items()})
        self.opt.load_state_dict(st["optimizer"], self.x.device)
        self.load_extra_state(st)
        self.zero_grad()

    def load_weights(self, state_dict):
        """Weights only (portable weights file): fresh optimiser, step count zero."""
        self.model.load_state_dict({k: v.to(self.x.device) for k, v in state_dict.items()})
        self.zero_grad()


def check_design(model, plan):
    """Parameter count from the config, no biases, tied output layer."""
    from boop import model2
    n = model.count_parameters()
    if n != plan["model"]["parameters"]:
        raise SystemExit(f"model has {n:,} parameters, config says {plan['model']['parameters']:,}")
    if any(name.endswith("bias") for name, _ in model.named_parameters()):
        raise SystemExit("unexpected bias parameters")
    if model.logits.__func__ is not model2.Boop2.logits:
        raise SystemExit("output layer is not the tied embedding")
    return n
