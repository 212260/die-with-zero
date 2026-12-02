"""
Comparison of the US empirical data cited in Chapter 3 of the book with the model (exact solve, 22-year sample, no annuitization). For education and research only; not investment advice.
Cited in the book (United States, not Taiwan):
  - BLS Consumer Expenditure Survey (2017): average annual spending of households headed by 55-64 is USD 65,000, 65-74 USD 55,000, 75+ USD 42,000
    -> relative to 55-64: 1 : 0.85 : 0.65 (book Chapter 3, pp. 46-47).
  - EBRI (2018): among those with USD 500,000 or more in assets before retirement, only a median of 11.8% of assets is spent over about 20 years of retirement (or until death);
    those with less than USD 200,000 spend about a quarter; those with a pension spend 4%, those without 34% (book Chapter 3, p. 45).
Model comparison: median consumption at 70 / at 60, 80 / 60; the fall in median wealth (survivors) from 65 to 85.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
import die_with_zero_model as M
import calibrate_medical as cm
import long_sample as ls


def job(a):
    level, gamma, med = a
    p = ls.make("短22年(2004-2025)", level)
    if med:
        m = cm.med_params(p.surv_table)
        p = replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0)
    p = replace(p, gamma=gamma)
    r = M.simulate(p, M.DPPolicy(p, "dp"), seed=100)
    C, W = r["C"], r["W"]
    i = lambda x: x - p.start
    c60, c70, c80 = [np.nanmedian(C[i(x)]) for x in (60, 70, 80)]
    w65 = W[i(65)]; w85 = W[i(85)]
    alive85 = ~np.isnan(w85)
    # among those still alive at 85: share of wealth at 65 spent (median at the individual level)
    ratio = (w65[alive85] - w85[alive85]) / np.maximum(w65[alive85], 1e-9)
    return dict(key=a, r70=c70 / c60, r80=c80 / c60, spent_med=float(np.median(np.clip(ratio, -5, 1))),
                w_ratio=float(np.nanmedian(w85) / np.nanmedian(w65)), c60=c60)


if __name__ == "__main__":
    tasks = [(l, g, m) for l in ("0.05", "原始") for g in (1.0, 4.0) for m in (False, True)]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(job, tasks))
    print("BLS（美國）：70 歲／60 歲 ≈ 0.85，80 歲／60 歲 ≈ 0.65；EBRI：高資產者 20 年約花 11.8% 的資產")
    for r in res:
        l, g, m = r["key"]
        print(f"股票 {l:>4} gamma={g:.0f} {'含醫療' if m else '無醫療'}: 消費中位 70/60 歲 {r['r70']:.2f}、80/60 歲 {r['r80']:.2f} | "
              f"65→85 歲存活者個人花掉財富的中位數比例 {r['spent_med']:.0%} | 財富中位數 85 歲／65 歲 {r['w_ratio']:.2f}")
