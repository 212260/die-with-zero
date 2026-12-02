"""
Committee follow-up checks (for education and research only; not investment advice). 22-year sample, equity shifted to 5%, official average medical cost, exact solve, annuity replacement rate 0.30, no annuitization.
In response to review comments:
  (1) The welfare comparison is circular -> add a "neutral utility" (enjoyment weights all 1, memory dividend 0), and express the welfare gap as an "equivalent annual consumption percentage" (multiply the benchmark's annual consumption by (1+x) so that its average lifetime utility catches up with die-with-zero).
  (2) The benchmark is too weak -> optimize fixed rules on a grid under the same utility: withdrawal rate w in {2,3,4,5,6,8}%, equity share e in {0.4,0.6,0.8,1.0} (from 65, withdraw w x wealth at 65 each year, plus the annuity);
      plus an "amortization" rule: annual consumption = annuity + current wealth / (95 - age) (at least 5 years).
  (3) Depletion-rate denominator -> report several: birth cohort as denominator, survivors to 65 as denominator, and the share of survivors to 85 whose wealth at 85 is < 0.05; report both shortfall and bequest.
Variants: A baseline (gamma=1), B neutral utility (gamma=1), C gamma=2.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import die_with_zero_model as M
import num_validation as nv

SEED = 100


class FixedRule:
    """From 65, annual consumption = annuity + w x wealth at 65; save a fixed 15% during working life; equity share e"""
    def __init__(self, p, w, e):
        self.p, self.w, self.e = p, w, e
    def act(self, a, W, st):
        p = self.p
        if a < p.retire:
            c = np.full_like(W, 0.85 * p.income)
        else:
            if "w65" not in st:
                st["w65"] = W.copy()
            c = p.pension + self.w * st["w65"]
        X = W + M.income(p, a)
        c = np.maximum(np.minimum(c, X), p.cmin)
        return c, np.full_like(W, self.e)


class Amort:
    """Amortization: consumption = annuity + current wealth / max(95 - age, 5); equity e"""
    def __init__(self, p, e):
        self.p, self.e = p, e
    def act(self, a, W, st):
        p = self.p
        if a < p.retire:
            c = np.full_like(W, 0.85 * p.income)
        else:
            c = p.pension + W / max(95 - a, 5)
        X = W + M.income(p, a)
        c = np.maximum(np.minimum(c, X), p.cmin)
        return c, np.full_like(W, self.e)


def lifetime_u(p, r, x):
    """Average lifetime utility after multiplying consumption by (1+x) (bequest excluded; equals welfare when b=0)"""
    C = r["C"]
    tot = np.zeros(C.shape[1])
    for i in range(C.shape[0]):
        a = p.start + i
        ok = ~np.isnan(C[i])
        tot += np.where(ok, p.beta ** i * M.enjoyment(p, a) * M.util(p, np.where(ok, C[i], 1.0) * (1 + x)), 0)
    return tot.mean()


def ce_gain(p, r_dp, r_base):
    """The factor (1+x) by which the benchmark's annual consumption must be multiplied to catch up with die-with-zero's average utility; returns x (may be negative)"""
    target = r_dp["welfare"].mean()
    lo, hi = -0.5, 5.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if lifetime_u(p, r_base, mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def metrics(p, r):
    C = r["C"]; W = r["W"]
    a65 = ~np.isnan(C[p.retire - p.start])
    out = dict(
        ex_cohort=float(r["exhausted"].mean()),
        ex_65=float(r["exhausted"][a65].mean()),
        gap_share=float((r["gap"] > 0).mean()), gap_mean=float(r["gap"].mean()),
        bq_mean=float(r["bq"].mean()), bq_med=float(np.median(r["bq"])),
        welfare=float(r["welfare"].mean()),
    )
    i85 = 85 - p.start
    ok = ~np.isnan(W[i85])
    out["w85_low"] = float((W[i85][ok] < 0.05).mean())
    return out


def job(variant):
    p = nv.base()
    if variant == "B":
        p = replace(p, health_floor=1.0, memory=0.0)
    elif variant == "C":
        p = replace(p, gamma=2.0)
    pol = M.DPPolicy(p, "dp")
    r_dp = M.simulate(p, pol, seed=SEED)
    rows = {"剩零 DP": (r_dp, None)}
    r4 = M.simulate(p, M.RuleOfThumb(p), seed=SEED); rows["4% 法則（60% 股）"] = (r4, None)
    best = None
    for w in (0.02, 0.03, 0.04, 0.05, 0.06, 0.08):
        for e in (0.4, 0.6, 0.8, 1.0):
            rr = M.simulate(p, FixedRule(p, w, e), seed=SEED)
            if best is None or rr["welfare"].mean() > best[0]:
                best = (rr["welfare"].mean(), w, e, rr)
    rows[f"最佳固定規則（提領 {best[1]:.0%}、股 {best[2]:.0%}）"] = (best[3], None)
    ba = None
    for e in (0.4, 0.6, 0.8, 1.0):
        rr = M.simulate(p, Amort(p, e), seed=SEED)
        if ba is None or rr["welfare"].mean() > ba[0]:
            ba = (rr["welfare"].mean(), e, rr)
    rows[f"最佳攤提式（股 {ba[1]:.0%}）"] = (ba[2], None)
    out = []
    for nm, (r, _) in rows.items():
        m = metrics(p, r)
        m["ce"] = 0.0 if r is r_dp else ce_gain(p, r_dp, r)
        out.append((nm, m))
    return variant, out


if __name__ == "__main__":
    names = {"A": "A 基準（gamma=1，含享受權重與記憶紅利）", "B": "B 中性效用（享受權重=1、記憶紅利=0，gamma=1）", "C": "C gamma=2"}
    with ProcessPoolExecutor(max_workers=3) as ex:
        res = dict(ex.map(job, ["A", "B", "C"]))
    for v in "ABC":
        print(f"\n== {names[v]} ==")
        print("  CE = 該策略每年消費需乘 (1+CE) 才追上剩零的一生效用（正數 = 剩零較好）")
        for nm, m in res[v]:
            print(f"  {nm:<28}: CE {m['ce']:+.1%} | 耗盡率（世代 {m['ex_cohort']:.1%}／65歲存活者 {m['ex_65']:.1%}）| 85歲存活者財富<0.05 {m['w85_low']:.1%} | "
                  f"有缺口 {m['gap_share']:.1%}、平均缺口 {m['gap_mean']:.2f} | 平均遺產 {m['bq_mean']:.2f}（中位 {m['bq_med']:.2f}）")
