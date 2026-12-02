"""Variant that brings the safety net into the decision (for education and research only; not investment advice). 22-year sample, equity shifted to an arithmetic 5%, official average medical cost, exact solve, annuity replacement rate 0.30, no annuitization.
Original model: when cash on hand is below the minimum living consumption cmin, the safety net fills the shortfall for free, and the shortfall does not enter the decision (the optimal policy does not save more to avoid a shortfall).
Variant: the shortfall enters utility. Each year shortfall gap = max(cmin - cash on hand after paying medical cost, 0), and utility is reduced by kappa x gap (kappa is the utility cost per unit of shortfall,
  kappa = 0 is the original model; kappa ~ the marginal utility at cmin (about 1/cmin x enjoyment weight when gamma=1) means "the money the safety net adds has no value to you"; larger kappa = stigma or screening cost of receiving assistance).
  The solve puts the penalty inside the expectation over medical shocks (the DP saves more to avoid a shortfall); the simulated welfare always subtracts the same penalty, so the DP, the 4% rule and the amortization rule are all compared with the same penalized utility.
Comparison: DP(kappa) (knows the shortfall is costly), DP(0) (as in the original model, does not know), the 4% rule, the best amortization rule (better of equity 60% / 100%).
"""
import os, sys, inspect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import die_with_zero_model as M
import baseline_check as bc
import num_validation as nv

_s = inspect.getsource(M.solve).replace(
    "V = (wts[None, :] * np.interp(Xn.ravel(), Wg, V).reshape(Xn.shape)).sum(1)",
    "rawc = Wg[:, None] + income(p, a) - m[None, :]; V = (wts[None, :] * (np.interp(Xn.ravel(), Wg, V).reshape(Xn.shape) - GAP_PEN * np.maximum(p.cmin - rawc, 0.0))).sum(1)")
assert "GAP_PEN" in _s
_m = inspect.getsource(M.simulate).replace(
    "gap_total = np.zeros(n); gap_years = np.zeros(n)", "gap_total = np.zeros(n); gap_years = np.zeros(n); pen_u = np.zeros(n)").replace(
    "gap_total += gap_i; gap_years += (gap_i > 0)", "gap_total += gap_i; gap_years += (gap_i > 0); pen_u += p.beta ** (a - p.start) * GAP_PEN * gap_i").replace(
    "gap=gap_total,", "gap=gap_total, pen_u=pen_u,")
assert "pen_u=pen_u" in _m and "pen_u +=" in _m
exec(_s, M.__dict__); exec(_m, M.__dict__)

SEEDS = (100, 101)
KAPPAS = (0.0, 2.0, 4.0, 8.0)


def evaluate(p, pol, kappa):
    v = []
    for s in SEEDS:
        r = M.simulate(p, pol, seed=s)
        v.append((r["welfare"].mean() - kappa * 0 - r["pen_u"].mean(), r["exhausted"].mean(), (r["gap"] > 0).mean(), r["gap"].mean(), r["bq"].mean()))
    return np.mean(v, 0)


def job(a):
    g, k = a
    p = replace(nv.base(), gamma=g)
    M.GAP_PEN = k
    pol_k = M.DPPolicy(p, "dp")
    M.GAP_PEN = 0.0
    pol_0 = M.DPPolicy(p, "dp")
    M.GAP_PEN = k
    out = {"DP(kappa)": evaluate(p, pol_k, k), "DP(0)": evaluate(p, pol_0, k), "4% 法則": evaluate(p, M.RuleOfThumb(p), k)}
    best = None
    for e in (0.6, 1.0):
        r = evaluate(p, bc.Amort(p, e), k)
        if best is None or r[0] > best[0]:
            best = r
    out["最佳攤提式"] = best
    return a, out


if __name__ == "__main__":
    tasks = [(g, k) for g in (1.0, 2.0) for k in KAPPAS]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = dict(ex.map(job, tasks))
    for g in (1.0, 2.0):
        print(f"== gamma={g:.0f}：欄位 = 含懲罰的福利｜耗盡率｜有缺口者｜平均缺口｜平均遺產 ==")
        for k in KAPPAS:
            print(f"  kappa={k:g}")
            for nm, v in res[(g, k)].items():
                print(f"    {nm:<10}: 福利 {v[0]:7.3f}｜耗盡率 {v[1]:.1%}｜有缺口者 {v[2]:.1%}｜平均缺口 {v[3]:.3f}｜平均遺產 {v[4]:.2f}")
            d = res[(g, k)]
            print(f"    福利差：DP(kappa) − DP(0) = {d['DP(kappa)'][0]-d['DP(0)'][0]:+.3f}；DP(kappa) − 4% 法則 = {d['DP(kappa)'][0]-d['4% 法則'][0]:+.3f}；DP(kappa) − 最佳攤提式 = {d['DP(kappa)'][0]-d['最佳攤提式'][0]:+.3f}")
