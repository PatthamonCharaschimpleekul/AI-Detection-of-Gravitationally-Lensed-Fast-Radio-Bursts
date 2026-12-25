"""Inference speed of the learned methods 4-7 on one GPU (ICAIIC reviewer 3).

    python -I speed.py

Uses train.scores unchanged (both orders, batches of 128, bf16, host-to-GPU copy included). Speed does not depend on the
weights or the pixel values, so random ones are used. Rounds are interleaved, so clock drift hits every model alike.
"""
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "01_training"))
from models import MODELS
from train import scores

N, ROUNDS = 4096, 7

if __name__ == "__main__":
    torch.manual_seed(0)
    A, B = torch.randn(N, 256, 160), torch.randn(N, 256, 160)
    nets = {k: M().cuda().eval() for k, M in MODELS.items()}
    for m in nets.values():  # warm-up: kernel selection, clocks
        assert np.isfinite(scores(m, A, B, "cuda")).all()
    rate = {k: [] for k in nets}
    for _ in range(ROUNDS):
        for k, m in nets.items():
            torch.cuda.synchronize()
            t = time.perf_counter()
            scores(m, A, B, "cuda")
            torch.cuda.synchronize()
            rate[k].append(N / (time.perf_counter() - t))
    print(torch.cuda.get_device_name(), "torch", torch.__version__)
    for k, m in nets.items():
        print(f"model {k} {type(m).__name__:15s} {sum(p.numel() for p in m.parameters()):7d} params  "
              f"median {np.median(rate[k]):7.0f} pairs/s  range {min(rate[k]):.0f} to {max(rate[k]):.0f}")
