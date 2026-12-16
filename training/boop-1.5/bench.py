"""Benchmark complete training updates at equal tokens per batch."""

import time, resource, torch
from boop.rotary import RotaryBoop, RotaryConfig

torch.set_num_threads(2)
torch.manual_seed(15)
m = RotaryBoop(RotaryConfig())
print(m.num_params(), torch.__version__)
opt = torch.optim.AdamW(m.parameters(), fused=True)
for length in (64, 128, 512):
    x = torch.randint(0, 1024, (1024 // length, length))
    for i in range(9):
        if i == 2:
            start = time.perf_counter()
        opt.zero_grad(set_to_none=True)
        loss = m(x, x)[1]
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
    print(
        length,
        round(7168 / (time.perf_counter() - start)),
        "tokens/s",
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "KiB peak RSS",
    )
