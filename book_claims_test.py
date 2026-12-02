"""
Directly tests two quantifiable claims in the book (exact solve, equity 5% and the official raw 12.77%, 22-year sample):
  (a) Net-worth peak: at what age are median and mean wealth highest? At what age is (median) consumption highest?
  (b) Rule 9, "take big risks when you have little to lose": how does the equity share (the optimal equity share at the median wealth of each age) change with age?
Scenarios: no medical cost, official average medical cost; gamma = 1, 4. For education and research only; not investment advice.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, simulate
import calibrate_real as cr
import calibrate_medical as cm
from test_gamma_health import setup


def job(a):
    lvl, med, g = a
    target = 0.05 if lvl == "5%" else float(np.mean([x[1] for x in cr.build_returns()]))
    p = replace(setup(target), gamma=g, exact_hist=True)
    if med:
        m = cm.med_params(p.surv_table)
        p = replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0)
    pol = DPPolicy(p, "dp")
    r = simulate(p, pol, seed=100)
    W, C = r["W"], r["C"]
    ages = np.arange(p.start, p.end)
    wmed = np.nanmedian(W, axis=1); wmean = np.nanmean(W, axis=1); cmed = np.nanmedian(C, axis=1)
    eq = {}
    for age in (30, 40, 50, 60, 70, 80):
        i = age - p.start
        x = wmed[i] + (0 if age >= p.retire else p.income) + (p.pension if age >= p.retire else 0)
        if med:
            x = max(x - cm_med(p, age), 0)
        eq[age] = float(np.interp(x, pol.Wg, pol.epol[i]))
    return dict(lvl=lvl, med=med, g=g, wmed_peak=int(ages[np.nanargmax(wmed)]), wmed_max=float(np.nanmax(wmed)),
                wmean_peak=int(ages[np.nanargmax(wmean)]), c_peak=int(ages[np.nanargmax(cmed)]), eq=eq,
                w_at={a_: float(wmed[a_ - p.start]) for a_ in (30, 45, 55, 65, 75, 85)})


def cm_med(p, a):
    from die_with_zero_model import med_mean
    return med_mean(p, a)


if __name__ == "__main__":
    tasks = [(l, m, g) for l in ("5%", "12.77%") for m in (False, True) for g in (1.0, 4.0)]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(job, tasks))
    for r in res:
        print(f"股票 {r['lvl']:>6} {'含醫療' if r['med'] else '無醫療'} gamma={r['g']:.0f}: 財富中位數高峰 {r['wmed_peak']} 歲（{r['wmed_max']:.1f}）"
              f" | 財富平均數高峰 {r['wmean_peak']} 歲 | 消費中位數高峰 {r['c_peak']} 歲"
              f" | 財富中位數 30/45/55/65/75/85 歲 = " + "/".join(f"{r['w_at'][a]:.1f}" for a in (30, 45, 55, 65, 75, 85)))
        print("     最佳股票比重（取該齡財富中位數） " + "  ".join(f"{a}歲 {v:.0%}" for a, v in r["eq"].items()))
