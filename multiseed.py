"""
Rerun with multiple random seeds to check whether earlier differences between groups are just noise. For education and research only; not investment advice.

Each seed s changes two things at once:
  solve_seed = s        the 120 return scenarios drawn when solving (used by the dynamic program)
  simulate seed = 100+s random numbers used to simulate 20,000 paths
Results are shown as "mean +/- standard deviation across seeds". If a difference is smaller than about 2 standard deviations, it cannot be called a real difference.

Three groups of checks:
  A. Die-with-zero policy vs the conventional 4% rule at real equity returns of 3/5/7/9% (8 seeds -> 5 seeds)
  B. Retirement annuity replacement rate 0.2/0.3/0.5 (under two return levels: 5% and the official sample's 12.77%)
  C. Annuitization share for gamma(1,2,4) x late-life enjoyment floor (0.3,1.0) (fair price; 3 seeds)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, RuleOfThumb, simulate
import die_with_zero_annuity as ann
from test_gamma_health import setup

NS = int(os.environ.get("MULTISEED_NS", "120"))   # number of return scenarios used in solving (default 120; raising it reduces solver noise)
EXACT = os.environ.get("MULTISEED_EXACT", "0") == "1"
SEEDS5 = [0, 1, 2, 3, 4]
SEEDS3 = [0, 1, 2]


def low_share(r, p):
    Cl = r["C"][p.retire - p.start:]
    ok = ~np.isnan(Cl)
    return float((Cl[ok] < 0.5).mean())


def job_A(args):
    target, s = args
    p = replace(setup(target), solve_seed=s, nS=NS, exact_hist=EXACT)
    pol = DPPolicy(p, "dp")
    r = simulate(p, pol, seed=100 + s)
    q = simulate(p, RuleOfThumb(p), seed=100 + s)
    return ("A", target, s, float(r["exhausted"].mean()), float(q["exhausted"].mean()),
            float(r["welfare"].mean() - q["welfare"].mean()), low_share(r, p), low_share(q, p))


def job_B(args):
    target, pension, s = args
    p = replace(setup(target), pension=pension, solve_seed=s, nS=NS, exact_hist=EXACT)
    r = simulate(p, DPPolicy(p, "dp"), seed=100 + s)
    return ("B", target, pension, s, float(r["exhausted"].mean()), low_share(r, p))


def job_C(args):
    g, hf, s = args
    p = replace(setup(0.05), gamma=g, health_floor=hf, solve_seed=s, nS=NS, exact_hist=EXACT)
    r0 = simulate(p, DPPolicy(p, "dp"), seed=100 + s)
    ap = ann.AnnuityPolicy(p, 0.0, "a")
    ra = ann.simulate_ann(p, ap, seed=100 + s)
    return ("C", g, hf, s, float(ra["alpha"].mean()), float(ra["welfare"].mean() - r0["welfare"].mean()),
            low_share(r0, p), low_share(ra, p))


def ms(x):
    x = np.array(x, float)
    return x.mean(), x.std(ddof=1)


def main():
    # official sample mean (used for the second return level of group B)
    import calibrate_real as cr
    eq_mean = float(np.mean([x[1] for x in cr.build_returns()]))

    tasks_A = [(t, s) for t in (0.03, 0.05, 0.07, 0.09) for s in SEEDS5]
    tasks_B = [(t, pen, s) for t in (0.05, eq_mean) for pen in (0.2, 0.3, 0.5) for s in SEEDS5]
    tasks_C = [(g, hf, s) for g in (1.0, 2.0, 4.0) for hf in (0.3, 1.0) for s in SEEDS3]
    with ProcessPoolExecutor(max_workers=20) as ex:
        fa = [ex.submit(job_A, t) for t in tasks_A]
        fb = [ex.submit(job_B, t) for t in tasks_B]
        fc = [ex.submit(job_C, t) for t in tasks_C]
        RA = [f.result() for f in fa]
        RB = [f.result() for f in fb]
        RC = [f.result() for f in fc]

    print(f"[求解情境數 nS = {NS}；exact_hist = {EXACT}（True = 直接用全部 22 年報酬等權重求解）]")
    print("== A. 股票實質報酬水準：剩零 DP vs 傳統 4% 法則（5 種種子，平均 ± 標準差）==")
    for t in (0.03, 0.05, 0.07, 0.09):
        rows = [r for r in RA if r[1] == t]
        ex_dp = ms([r[3] for r in rows]); ex_rule = ms([r[4] for r in rows]); wd = ms([r[5] for r in rows])
        lo_dp = ms([r[6] for r in rows]); lo_rule = ms([r[7] for r in rows])
        print(f"  股票 {t:.0%}: 耗盡率 DP {ex_dp[0]:5.1%}±{ex_dp[1]:4.1%} | 4%法則 {ex_rule[0]:5.1%}±{ex_rule[1]:4.1%} | "
              f"低消費占比 DP {lo_dp[0]:5.1%}±{lo_dp[1]:4.1%} 4%法則 {lo_rule[0]:5.1%}±{lo_rule[1]:4.1%} | "
              f"福利差(DP-4%) {wd[0]:+.2f}±{wd[1]:.2f}")

    print("\n== B. 退休年金替代率（剩零 DP，5 種種子）==")
    for t in (0.05, eq_mean):
        print(f"  股票實質報酬平均 {t:.2%}:")
        for pen in (0.2, 0.3, 0.5):
            rows = [r for r in RB if r[1] == t and r[2] == pen]
            e = ms([r[4] for r in rows]); l = ms([r[5] for r in rows])
            print(f"    年金={pen:.1f}  耗盡率 {e[0]:5.1%}±{e[1]:4.1%}   低消費占比 {l[0]:5.1%}±{l[1]:4.1%}")

    print("\n== C. 年金化比例（股票 5%，公平價；3 種種子）==")
    for g in (1.0, 2.0, 4.0):
        for hf in (0.3, 1.0):
            rows = [r for r in RC if r[1] == g and r[2] == hf]
            a = ms([r[4] for r in rows]); w = ms([r[5] for r in rows])
            l0 = ms([r[6] for r in rows]); l1 = ms([r[7] for r in rows])
            print(f"  gamma={g:.0f} 享受下限={hf:.1f}: 年金化 {a[0]:4.0%}±{a[1]:4.1%} | 福利增加 {w[0]:+.3f}±{w[1]:.3f} | "
                  f"低消費占比 無年金 {l0[0]:5.1%} → 有年金 {l1[0]:5.1%}")


if __name__ == "__main__":
    main()
