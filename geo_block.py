"""Robustness of return settings: lock geometric returns, block bootstrap (for education and research only; not investment advice). Exact solve, gamma baseline 1 (core comparison) and annuity gamma 1, 2, 4.
  A. Shift equity returns by a constant to a specified "geometric mean" (instead of locking only the arithmetic mean), geometric 3% and 5%.
     The report originally shifted to lock the arithmetic mean at 5%; the larger the sample standard deviation, the lower the geometric return (22 years sigma~25%, 54 years sigma~40%).
  B. Block bootstrap: the solve still assumes independence across years (exact solve, all historical years equally weighted); only the "simulated paths" are replaced with a stationary bootstrap (mean block length L),
     to test the effect of serial correlation (consecutive low returns) on the depletion rate of die-with-zero and the 4% rule. L=1 equals the original independent draws (control).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
import die_with_zero_model as M
import die_with_zero_annuity as ann
import long_sample as ls

ORIG_DRAW = M.draw_returns
SEEDS = (100, 101)
SAMPLES = ("短22年(2004-2025)", "長54年(1972-2025)")


def make_geo(sample, geo):
    """Add a constant c to the simple equity return so that the geometric mean = geo (bisection)"""
    p = ls.make(sample, "原始")
    eq = p.hist[:, 0] - 1
    lo, hi = -0.9 - eq.min(), 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        g = float(np.exp(np.mean(np.log(1 + eq + mid))) - 1)
        lo, hi = (mid, hi) if g < geo else (lo, mid)
    return replace(p, hist=np.column_stack([1 + eq + mid, p.hist[:, 1]]))


def moments(p):
    eq = p.hist[:, 0] - 1
    return float(eq.mean()), float(eq.std()), float(np.exp(np.mean(np.log(1 + eq))) - 1)


def _stats(p, seeds=SEEDS):
    pol = M.DPPolicy(p, "dp"); v = []
    for s in seeds:
        r = M.simulate(p, pol, seed=s); q = M.simulate(p, M.RuleOfThumb(p), seed=s)
        v.append((r["exhausted"].mean(), q["exhausted"].mean(), r["welfare"].mean() - q["welfare"].mean()))
    return np.mean(v, 0)


def job_A(a):
    sample, geo = a
    p = make_geo(sample, geo)
    am, sd, gm = moments(p)
    ex, exq, dw = _stats(p)
    alpha = {}
    for g in (1.0, 2.0, 4.0):
        pg = replace(p, gamma=g, health_floor=0.3)
        pol = M.DPPolicy(pg, "dp"); ap = ann.AnnuityPolicy(pg, 0.0, "a"); v = []
        for s in SEEDS:
            r0 = M.simulate(pg, pol, seed=s); ra = ann.simulate_ann(pg, ap, seed=s)
            v.append((ra["alpha"].mean(), ra["welfare"].mean() - r0["welfare"].mean()))
        alpha[g] = np.mean(v, 0).tolist()
    return ("A", sample, geo, dict(am=am, sd=sd, gm=gm, ex=ex, exq=exq, dw=dw, alpha=alpha))


class _Block:
    """Stationary bootstrap: with probability 1/L redraw the starting point, otherwise continue to the next year (circular). Restarts for each simulate (new rng)."""
    def __init__(self, L, orig):
        self.L, self.orig, self.state = L, orig, {}

    def __call__(self, p, n, rng):
        if p.hist is None or self.L <= 1:
            return self.orig(p, n, rng)
        m = len(p.hist)
        st = self.state.get(id(rng))
        if st is None or st[0] is not rng:
            idx = rng.integers(0, m, n)
        else:
            idx = st[1]
            new = rng.random(n) < 1.0 / self.L
            idx = np.where(new, rng.integers(0, m, n), (idx + 1) % m)
        self.state[id(rng)] = (rng, idx)
        return p.hist[idx, 0], p.hist[idx, 1]


def job_B(a):
    sample, L = a
    p = ls.make(sample, "0.05")
    pol = M.DPPolicy(p, "dp")                      # the solve does not sample (exact_hist), so it is not affected by blocks
    M.draw_returns = _Block(L, ORIG_DRAW)
    v = []
    for s in SEEDS:
        M.draw_returns.state = {}
        r = M.simulate(p, pol, seed=s); q = M.simulate(p, M.RuleOfThumb(p), seed=s)
        v.append((r["exhausted"].mean(), q["exhausted"].mean(), r["welfare"].mean() - q["welfare"].mean()))
    return ("B", sample, L, np.mean(v, 0).tolist())


def run(t):
    return {"A": job_A, "B": job_B}[t[0]](t[1])


if __name__ == "__main__":
    tasks = [("A", (sm, g)) for sm in SAMPLES for g in (0.03, 0.05)] + [("B", (sm, L)) for sm in SAMPLES for L in (1, 3, 5)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(run, tasks))
    print("== A. 股票報酬鎖『幾何平均』（對照：原本鎖算術平均 5%）==")
    for k, sm, geo, v in res:
        if k == "A":
            al = v["alpha"]
            print(f"  {sm} 幾何 {geo:.0%}（平移後算術 {v['am']:.2%}、σ {v['sd']:.1%}、幾何 {v['gm']:.2%}）: 剩零耗盡率 {v['ex']:.1%}｜4% 法則 {v['exq']:.1%}｜福利差 {v['dw']:+.2f}"
                  f"｜年金化 γ1 {al[1.0][0]:.0%}（福利 {al[1.0][1]:+.2f}）γ2 {al[2.0][0]:.0%}（{al[2.0][1]:+.2f}）γ4 {al[4.0][0]:.0%}（{al[4.0][1]:+.2f}）")
    print("\n== A0. 對照：原本鎖算術平均 5% ==")
    for sm in SAMPLES:
        p = ls.make(sm, "0.05"); am, sd, gm = moments(p); ex, exq, dw = _stats(p)
        print(f"  {sm}: 算術 {am:.2%}、σ {sd:.1%}、幾何 {gm:.2%}｜剩零耗盡率 {ex:.1%}｜4% 法則 {exq:.1%}｜福利差 {dw:+.2f}")
    print("\n== B. 區塊自助法模擬（求解假設獨立；算術 5%；L 為平均區塊長，1 = 原本）==")
    for k, sm, L, v in res:
        if k == "B":
            print(f"  {sm} L={L}: 剩零耗盡率 {v[0]:.1%}｜4% 法則 {v[1]:.1%}｜福利差 {v[2]:+.2f}")
