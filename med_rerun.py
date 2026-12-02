"""
Rerun the core checks after adding out-of-pocket medical spending (exact solve, 22-year sample). For education and research only; not investment advice.
Scenarios (medical parameters in calibrate_medical.py):
  No medical        = the earlier setup
  Official average  = official average out-of-pocket, no random shocks (sigma=0)
  Add randomness    = official average + random shocks sigma=1.0 (the dispersion is an assumption)
  Doubled out-of-pocket = average out-of-pocket x2 (covers out-of-pocket LTC that the official data may not include) + sigma=1.0
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from dataclasses import replace
from die_with_zero_model import Params, DPPolicy, RuleOfThumb, simulate
import die_with_zero_annuity as ann
import calibrate_real as cr
import calibrate_medical as cm
from test_gamma_health import setup

SCEN = ("無醫療", "官方平均", "加隨機", "自付加倍")
SEEDS = (100, 101)


def make(scen, target, **kw):
    p = replace(setup(target), exact_hist=True, **kw)
    if scen == "無醫療":
        return p
    m = cm.med_params(p.surv_table)
    mult = 2.0 if scen == "自付加倍" else 1.0
    sig = 0.0 if scen == "官方平均" else 1.0
    return replace(p, med_scale=m["med_scale"] * mult, med_work=m["med_work"] * mult, med_k=m["med_k"], med_sigma=sig)


def low_share(r, p):
    Cl = r["C"][p.retire - p.start:]; ok = ~np.isnan(Cl)
    return float((Cl[ok] < 0.5).mean())


def job_A(a):
    scen, level = a
    target = 0.05 if level == "5%" else float(np.mean([x[1] for x in cr.build_returns()]))
    p = make(scen, target); pol = DPPolicy(p, "dp")
    v = []
    for s in SEEDS:
        r = simulate(p, pol, seed=s); q = simulate(p, RuleOfThumb(p), seed=s)
        v.append((r["exhausted"].mean(), q["exhausted"].mean(), r["welfare"].mean() - q["welfare"].mean(),
                  low_share(r, p), np.nanmedian(r["C"][85 - p.start]), np.median(r["bq"]),
                  q["welfare"].mean(), r["welfare"].mean()))
    return ("A", scen, level, np.mean(v, 0).tolist())


def job_B(a):
    scen, pen = a
    p = make(scen, 0.05, pension=pen); pol = DPPolicy(p, "dp")
    return ("B", scen, pen, float(np.mean([simulate(p, pol, seed=s)["exhausted"].mean() for s in SEEDS])))


def job_C(a):
    scen, g, hf = a
    p = make(scen, 0.05, gamma=g, health_floor=hf)
    pol = DPPolicy(p, "dp"); ap = ann.AnnuityPolicy(p, 0.0, "a")
    v = []
    for s in SEEDS:
        r0 = simulate(p, pol, seed=s); ra = ann.simulate_ann(p, ap, seed=s)
        v.append((ra["alpha"].mean(), ra["welfare"].mean() - r0["welfare"].mean()))
    return ("C", scen, (g, hf), np.mean(v, 0).tolist())


def main():
    tasks = []
    for sc in SCEN:
        for (g, hf) in ((1.0, 0.3), (2.0, 0.3), (4.0, 0.3), (2.0, 1.0)):
            tasks.append((job_C, (sc, g, hf)))
    for sc in SCEN:
        for lv in ("5%", "12.77%"):
            tasks.append((job_A, (sc, lv)))
        for pen in (0.2, 0.25, 0.3, 0.5):
            tasks.append((job_B, (sc, pen)))
    res = []
    with ProcessPoolExecutor(max_workers=5) as ex:
        for fu in as_completed([ex.submit(f, a) for f, a in tasks]):
            r = fu.result(); res.append(r); print("done", r[:3], flush=True)
    print("\n== A. 剩零 DP vs 傳統 4% 法則（年金替代率 0.30）==")
    for lv in ("5%", "12.77%"):
        for sc in SCEN:
            r = [x for x in res if x[0] == "A" and x[1] == sc and x[2] == lv][0][3]
            print(f"  股票 {lv:>6} {sc}: 耗盡率 DP {r[0]:5.1%} | 4%法則 {r[1]:5.1%} | 福利差 {r[2]:+.2f} | "
                  f"DP 低消費占比 {r[3]:5.1%} | 85歲消費中位 {r[4]:.2f} | 遺產中位 {r[5]:.2f}")
    print("\n== B. 年金替代率對剩零 DP 耗盡率（股票 5%）==")
    for sc in SCEN:
        d = {x[2]: x[3] for x in res if x[0] == "B" and x[1] == sc}
        print(f"  {sc}: " + "  ".join(f"{k:.2f}→{d[k]:5.1%}" for k in (0.2, 0.25, 0.3, 0.5)))
    print("\n== C. 65 歲年金化比例（股票 5%，公平價）==")
    for sc in SCEN:
        parts = []
        for k in ((1.0, 0.3), (2.0, 0.3), (4.0, 0.3), (2.0, 1.0)):
            r = [x for x in res if x[0] == "C" and x[1] == sc and x[2] == k][0][3]
            parts.append(f"γ{k[0]:.0f}/下限{k[1]:.1f}: {r[0]:3.0%}（福利 {r[1]:+.2f}）")
        print(f"  {sc}: " + " | ".join(parts))


if __name__ == "__main__":
    main()
