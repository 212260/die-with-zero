"""Verifies whether the bottom of the U shape moves with the minimum living consumption cmin (exact solve, equity 5%, 22-year sample)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, simulate
from test_gamma_health import setup

def job(a):
    cmin, pen = a
    p = replace(setup(0.05), cmin=cmin, pension=pen, exact_hist=True)
    r = simulate(p, DPPolicy(p, "dp"), seed=100)
    return cmin, pen, float(r["exhausted"].mean())

if __name__ == "__main__":
    tasks = [(c, pen) for c in (0.15, 0.25, 0.35) for pen in (0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5)]
    with ProcessPoolExecutor(max_workers=5) as ex:
        res = list(ex.map(job, tasks))
    for c in (0.15, 0.25, 0.35):
        row = [(pen, e) for cc, pen, e in res if cc == c]
        best = min(row, key=lambda x: x[1])
        print(f"cmin={c:.2f}: " + "  ".join(f"{pen:.2f}→{e:5.1%}" for pen, e in row) + f"   谷底在 {best[0]:.2f}")
