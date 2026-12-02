"""
Test of book Rule 2, "memory dividend: the earlier the better": vary the memory-dividend weight `memory` (the extra weight on experiences when young, declining linearly to 0),
and see how the consumption path, spending peak and depletion rate change (exact solve, 22-year sample, equity 5%, no medical cost, annuity replacement rate 0.30).
Welfare is not comparable across different `memory` values (the weights change), so only behavioral indicators are examined. For education and research only; not investment advice.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, simulate
import long_sample as ls


def job(a):
    mem, g = a
    p = replace(ls.make("短22年(2004-2025)", "0.05"), memory=mem, gamma=g)
    r = simulate(p, DPPolicy(p, "dp"), seed=100)
    C = r["C"]; ages = np.arange(p.start, p.end); cm = np.nanmedian(C, axis=1)
    i = lambda a_: a_ - p.start
    return dict(mem=mem, g=g, peak=int(ages[cm.argmax()]), c35=float(cm[i(35)]), c45=float(cm[i(45)]), c55=float(cm[i(55)]),
                c65=float(cm[i(65)]), c85=float(cm[i(85)]), w65=float(np.nanmedian(r["W"][i(65)])), ex=float(r["exhausted"].mean()))


if __name__ == "__main__":
    tasks = [(m, g) for g in (1.0, 4.0) for m in (0.0, 0.15, 0.30, 0.60, 1.0)]
    with ProcessPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(job, tasks))
    for r in res:
        print(f"gamma={r['g']:.0f} 記憶紅利={r['mem']:.2f}: 花錢高峰 {r['peak']} 歲 | 消費中位數 35/45/55/65/85 歲 = "
              f"{r['c35']:.2f}/{r['c45']:.2f}/{r['c55']:.2f}/{r['c65']:.2f}/{r['c85']:.2f} | 65歲財富中位 {r['w65']:.2f} | 耗盡率 {r['ex']:.1%}")
