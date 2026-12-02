"""
Rerun the out-of-pocket medical scenarios with the 54-year sample (1972-2025) (exact solve). For education and research only; not investment advice.
Equity levels: raw (arithmetic mean 17.9%, standard deviation 40%) and shifted to 5% (arithmetic mean).
Medical scenarios as in med_rerun.py: no medical / official average / add randomness (sigma=1) / doubled out-of-pocket.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, RuleOfThumb, simulate
import die_with_zero_annuity as ann
import calibrate_medical as cm
import long_sample as ls

SCEN = ("無醫療", "官方平均", "加隨機", "自付加倍")
SEEDS = (100, 101)
SAMPLE = "長54年(1972-2025)"


def make(scen, level, **kw):
    p = replace(ls.make(SAMPLE, level), **kw)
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
    scen, lv = a
    p = make(scen, lv); pol = DPPolicy(p, "dp"); v = []
    for s in SEEDS:
        r = simulate(p, pol, seed=s); q = simulate(p, RuleOfThumb(p), seed=s)
        v.append((r["exhausted"].mean(), q["exhausted"].mean(), r["welfare"].mean() - q["welfare"].mean(),
                  low_share(r, p), np.nanmedian(r["C"][85 - p.start]), np.median(r["bq"])))
    return ("A", scen, lv, np.mean(v, 0).tolist())


def job_B(a):
    scen, lv, pen = a
    p = make(scen, lv, pension=pen); pol = DPPolicy(p, "dp")
    return ("B", scen, (lv, pen), float(np.mean([simulate(p, pol, seed=s)["exhausted"].mean() for s in SEEDS])))


def job_C(a):
    scen, lv, g, hf = a
    p = make(scen, lv, gamma=g, health_floor=hf)
    pol = DPPolicy(p, "dp"); ap = ann.AnnuityPolicy(p, 0.0, "a"); v = []
    for s in SEEDS:
        r0 = simulate(p, pol, seed=s); ra = ann.simulate_ann(p, ap, seed=s)
        v.append((ra["alpha"].mean(), ra["welfare"].mean() - r0["welfare"].mean()))
    return ("C", scen, (lv, g, hf), np.mean(v, 0).tolist())


def main():
    levels = ("原始", "0.05")
    tasks = []
    for sc in SCEN:
        for lv in levels:
            for (g, hf) in ((1.0, 0.3), (2.0, 0.3), (4.0, 0.3), (2.0, 1.0)):
                tasks.append((job_C, (sc, lv, g, hf)))
    for sc in SCEN:
        for lv in levels:
            tasks.append((job_A, (sc, lv)))
            for pen in (0.2, 0.3, 0.4, 0.5):
                tasks.append((job_B, (sc, lv, pen)))
    res = []
    with ProcessPoolExecutor(max_workers=5) as ex:
        for fu in as_completed([ex.submit(f, a) for f, a in tasks]):
            r = fu.result(); res.append(r); print("done", r[:3], flush=True)
    print("\n== A. 剩零 DP vs 傳統 4% 法則（54 年樣本，年金替代率 0.30）==")
    for lv in levels:
        for sc in SCEN:
            r = [x for x in res if x[0] == "A" and x[1] == sc and x[2] == lv][0][3]
            print(f"  股票水準={lv} {sc}: 耗盡率 DP {r[0]:5.1%} | 4%法則 {r[1]:5.1%} | 福利差 {r[2]:+.2f} | "
                  f"DP 低消費占比 {r[3]:5.1%} | 85歲消費中位 {r[4]:.2f} | 遺產中位 {r[5]:.2f}")
    print("\n== B. 年金替代率對剩零 DP 耗盡率 ==")
    for lv in levels:
        for sc in SCEN:
            d = {x[2][1]: x[3] for x in res if x[0] == "B" and x[1] == sc and x[2][0] == lv}
            print(f"  股票水準={lv} {sc}: " + "  ".join(f"{k:.1f}→{d[k]:5.1%}" for k in (0.2, 0.3, 0.4, 0.5)))
    print("\n== C. 65 歲年金化比例（公平價）==")
    for lv in levels:
        for sc in SCEN:
            parts = []
            for k in ((1.0, 0.3), (2.0, 0.3), (4.0, 0.3), (2.0, 1.0)):
                r = [x for x in res if x[0] == "C" and x[1] == sc and x[2] == (lv,) + k][0][3]
                parts.append(f"γ{k[0]:.0f}/下限{k[1]:.1f}: {r[0]:3.0%}")
            print(f"  股票水準={lv} {sc}: " + " | ".join(parts))


if __name__ == "__main__":
    main()
