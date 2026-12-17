"""Decoupled AdamW and the learning-rate schedule shared by every Boop back-end."""

import math


class AdamW:
    """Decoupled AdamW whose step-dependent numbers arrive as one device tensor, so a compiled update
    graph (XLA) is the same every step. Weight decay applies to 2-D matrices other than the embedding."""

    def __init__(self, model, betas, eps, weight_decay):
        import torch
        self.b1, self.b2 = betas
        self.eps, self.wd = eps, weight_decay
        self.names, self.params, self.decay = [], [], []
        for n, p in model.named_parameters():
            self.names.append(n)
            self.params.append(p)
            self.decay.append(p.dim() == 2 and not n.startswith("embed"))
        self.m = [torch.zeros_like(p) for p in self.params]
        self.v = [torch.zeros_like(p) for p in self.params]
        self.param_groups = [{"params": self.params}]  # for torch_xla's xm.reduce_gradients
        self.steps = 0

    def step(self, hp):
        """hp = tensor([lr, 1 - b1^t, 1 - b2^t]) on the device."""
        import torch
        lr, bc1, bc2 = hp[0], hp[1], hp[2]
        with torch.no_grad():
            for p, m, v, d in zip(self.params, self.m, self.v, self.decay):
                g = p.grad
                m.mul_(self.b1).add_(g, alpha=1 - self.b1)
                v.mul_(self.b2).addcmul_(g, g, value=1 - self.b2)
                if d:
                    p.mul_(1 - lr * self.wd)
                p.sub_((lr / bc1) * m / ((v / bc2).sqrt() + self.eps))
        self.steps += 1

    def hyper(self, lr):
        t = self.steps + 1
        return [lr, 1 - self.b1 ** t, 1 - self.b2 ** t]

    def state_dict(self):
        return {"steps": self.steps, "m": {n: m.cpu() for n, m in zip(self.names, self.m)},
                "v": {n: v.cpu() for n, v in zip(self.names, self.v)}}

    def load_state_dict(self, s, device):
        self.steps = s["steps"]
        for i, n in enumerate(self.names):
            self.m[i].copy_(s["m"][n].to(device))
            self.v[i].copy_(s["v"][n].to(device))


def lr_at(phase, u, updates):
    """Linear warm-up, then cosine decay to final_lr_fraction * peak over the phase's updates."""
    peak, wu, fin = phase["peak_lr"], phase["warmup_updates"], phase["final_lr_fraction"]
    if u < wu:
        return peak * (u + 1) / wu
    t = (u - wu) / max(1, updates - wu)
    return peak * (fin + (1 - fin) * 0.5 * (1 + math.cos(math.pi * min(1.0, t))))
