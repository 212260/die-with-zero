"""
Rerun the core conclusions with longer historical return samples (exact solve: all historical years equally weighted). For education and research only; not investment advice.

Samples:
  Short, 22 years = 2004-2025 (used before)
  Medium, 31 years = 1995-2025
  Long, 54 years = 1972-2025 (equities in 1972-2003 use "price index + assumed dividend yield"; safe asset in 1972-1994 uses the rediscount rate + spread)
Levels:
  Raw = no shift, use the real returns of that sample directly
  5%   = shift the (arithmetic) mean equity return to 5%, same approach as the earlier report
The exact solve involves no sampling, so only 2 simulation seeds are used; noise is about 0.3 percentage points.
"""
import os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from dataclasses import replace
from die_with_zero_model import Params, DPPolicy, RuleOfThumb, simulate
import die_with_zero_annuity as ann
import calibrate_real as cr

SEEDS = (100, 101)
SAMPLES = {"短22年(2004-2025)": (2004, 2025), "中31年(1995-2025)": (1995, 2025), "長54年(1972-2025)": (1972, 2025)}


def load():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "long_real_returns.csv"), encoding="utf-8") as f:
        return [(int(r["year"]), float(r["real_equity"]), float(r["real_safe"])) for r in csv.DictReader(f)]


def make(sample, level):
    lo, hi = SAMPLES[sample]
    rows = [r for r in load() if lo <= r[0] <= hi]
    eq = np.array([r[1] for r in rows]); bd = np.array([r[2] for r in rows])
    if level != "原始":
        eq = eq - (eq.mean() - float(level))
    base = Params()
    q, _, _ = cr.build_mortality(base)
    hist = np.column_stack([1 + eq, 1 + bd])
    return replace(base, surv_table=q, hist=hist, pension=0.30, exact_hist=True)


def low_share(r, p):
    Cl = r["C"][p.retire - p.start:]; ok = ~np.isnan(Cl)
    return float((Cl[ok] < 0.5).mean())


def job_A(a):
    sample, level = a
    p = make(sample, level); pol = DPPolicy(p, "dp")
    v = []
    for s in SEEDS:
        r = simulate(p, pol, seed=s); q = simulate(p, RuleOfThumb(p), seed=s)
        v.append((r["exhausted"].mean(), q["exhausted"].mean(), r["welfare"].mean() - q["welfare"].mean(),
                  low_share(r, p), low_share(q, p)))
    return ("A", sample, level, np.mean(v, 0).tolist())


def job_B(a):
    sample, level, pen = a
    p = replace(make(sample, level), pension=pen); pol = DPPolicy(p, "dp")
    v = [(simulate(p, pol, seed=s)["exhausted"].mean()) for s in SEEDS]
    return ("B", sample, level, pen, float(np.mean(v)))


def job_C(a):
    sample, level, g, hf = a
    p = replace(make(sample, level), gamma=g, health_floor=hf)
    pol = DPPolicy(p, "dp"); ap = ann.AnnuityPolicy(p, 0.0, "a")
    v = []
    for s in SEEDS:
        r0 = simulate(p, pol, seed=s); ra = ann.simulate_ann(p, ap, seed=s)
        v.append((ra["alpha"].mean(), ra["welfare"].mean() - r0["welfare"].mean()))
    return ("C", sample, level, g, hf, np.mean(v, 0).tolist())


def main():
    levels = ("原始", "0.05")
    tasks = []
    for sm in SAMPLES:
        for lv in levels:
            for g in (1.0, 2.0, 4.0):
                for hf in (0.3, 1.0):
                    tasks.append((job_C, (sm, lv, g, hf)))
    for sm in SAMPLES:
        for lv in levels:
            tasks.append((job_A, (sm, lv)))
            for pen in (0.2, 0.3, 0.5):
                tasks.append((job_B, (sm, lv, pen)))
    res = []
    with ProcessPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(f, a) for f, a in tasks]
        for fu in as_completed(futs):
            r = fu.result(); res.append(r); print("done", r[:3], flush=True)

    print("\n== 各樣本的實質報酬統計 ==")
    for sm in SAMPLES:
        lo, hi = SAMPLES[sm]; rows = [r for r in load() if lo <= r[0] <= hi]
        eq = np.array([r[1] for r in rows]); bd = np.array([r[2] for r in rows])
        print(f"  {sm}: 股票 算術平均 {eq.mean():.2%} 幾何 {np.exp(np.log1p(eq).mean())-1:.2%} 標準差 {eq.std(ddof=1):.2%} | "
              f"安全資產 平均 {bd.mean():.2%} 標準差 {bd.std(ddof=1):.2%}")
    print("\n== A. 剩零 DP vs 傳統 4% 法則（年金替代率 0.30）==")
    for sm in SAMPLES:
        for lv in levels:
            r = [x for x in res if x[0] == "A" and x[1] == sm and x[2] == lv][0][3]
            print(f"  {sm} 股票水準={lv}: 耗盡率 DP {r[0]:5.1%} | 4%法則 {r[1]:5.1%} | 低消費占比 DP {r[3]:5.1%} 4%法則 {r[4]:5.1%} | 福利差 {r[2]:+.2f}")
    print("\n== B. 年金替代率對剩零 DP 耗盡率 ==")
    for sm in SAMPLES:
        for lv in levels:
            vals = {x[3]: x[4] for x in res if x[0] == "B" and x[1] == sm and x[2] == lv}
            print(f"  {sm} 股票水準={lv}: 0.2→{vals[0.2]:5.1%}  0.3→{vals[0.3]:5.1%}  0.5→{vals[0.5]:5.1%}")
    print("\n== C. 65 歲年金化比例（公平價）==")
    for sm in SAMPLES:
        for lv in levels:
            parts = []
            for g in (1.0, 2.0, 4.0):
                for hf in (0.3, 1.0):
                    r = [x for x in res if x[0] == "C" and x[1] == sm and x[2] == lv and x[3] == g and x[4] == hf][0][5]
                    parts.append(f"γ{g:.0f}/下限{hf:.1f}:{r[0]:3.0%}")
            print(f"  {sm} 股票水準={lv}: " + "  ".join(parts))


if __name__ == "__main__":
    main()
