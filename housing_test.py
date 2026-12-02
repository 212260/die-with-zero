"""Housing as late-life liquidity (illustrative): at the start of age house_age, net housing equity H (multiple of annual income) is converted into cash. H and the conversion age are both assumptions; there are no Taiwan age-specific housing data.
Exact solve, 22-year sample, equity shifted to 5%, official average medical cost, gamma=1. Look at the depletion rate and shortfall of the die-with-zero policy. For education and research."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import die_with_zero_model as M, num_validation as nv
def job(a):
    H, age = a
    p = nv.base(house_h=H, house_age=age)
    pol = M.DPPolicy(p, "dp"); v = []
    for s in (100, 101):
        r = M.simulate(p, pol, seed=s)
        v.append((r["exhausted"].mean(), (r["gap"] > 0).mean(), r["gap"].mean(), np.nanmedian(r["C"][85 - p.start]), r["bq"].mean()))
    return a, np.mean(v, 0)
if __name__ == "__main__":
    tasks = [(0.0, 75)] + [(H, ag) for H in (3.0, 6.0, 10.0) for ag in (65, 75, 85)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        for a, v in ex.map(job, tasks):
            print(f"房產 H={a[0]:>4.1f} 倍年收入、{a[1]} 歲轉現: 耗盡率 {v[0]:.1%} | 有缺口者 {v[1]:.1%} | 平均缺口 {v[2]:.2f} | 85歲消費中位 {v[3]:.2f} | 平均遺產 {v[4]:.2f}")
