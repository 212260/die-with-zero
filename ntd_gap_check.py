"""Why does the browser engine's median wealth sit 8-10% above the Python solver? (for education and research only)
Hypothesis: engine.js moment-matches its common-random-number return sample (sample mean forced to 1+mu), the Python solver does not, so Python's
solved policy carries the sampling error of the mean return (sd ~ sigma/sqrt(nS)). This script solves the baseline with Python at several nS/seeds,
with and without moment-matching, and prints age-65 median wealth (NT$ 10k) and age-65 monthly consumption.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dataclasses import replace
from multiprocessing import Pool
import die_with_zero_model as dz
from die_with_zero_model import DPPolicy, simulate
import ntd_golden as ng

_orig = dz.draw_returns
def mm_draw(p, n, rng):
    Re, Rb = _orig(p, n, rng)
    return Re * (1 + p.mu_e) / Re.mean(), Rb * (1 + p.mu_b) / Rb.mean()

def job(x):
    nS, seed, mm = x
    dz.draw_returns = mm_draw if mm else _orig
    p, U = ng.build({}); p = replace(p, nS=nS, solve_seed=seed)
    r = simulate(p, DPPolicy(p, "x"), n=6000, seed=7)
    from ntd_common import total_cons
    W65 = np.nanmedian(r["W"][65 - p.start]); T = np.nanmedian(total_cons(p, r)[65 - p.start])
    return x, W65 * U / 1e4, T * U / 12

if __name__ == "__main__":
    grid = [(nS, sd, mm) for mm in (False, True) for nS in (80, 600) for sd in (1, 2, 3, 4)]
    with Pool(min(8, os.cpu_count() or 4)) as pool:
        res = pool.map(job, grid)
    for mm in (False, True):
        for nS in (80, 600):
            v = [(w, t) for (n, s, m), w, t in res if n == nS and m == mm]
            print(f"moment-match={mm!s:5} nS={nS:<4} age-65 wealth (萬) per seed: {[round(w) for w, _ in v]}  mean {np.mean([w for w, _ in v]):.0f}  | monthly cons: {[round(t) for _, t in v]}")
