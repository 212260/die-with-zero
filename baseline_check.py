"""
委員會補測（教育／研究用途，不構成投資建議）。22 年樣本、股票平移到 5%、官方平均醫療、精確求解、年金替代率 0.30、無年金化。
針對審查意見：
  (1) 福利比較同義反復 → 加「中性效用」（享受權重全 1、記憶紅利 0），並把福利差換成「等價年消費百分比」（把基準策略每年消費乘 (1+x)，使其平均一生效用追上剩零）。
  (2) 基準太弱 → 在「同一效用」下對固定規則做格點最佳化：提領率 w ∈ {2,3,4,5,6,8}%、股票比重 e ∈ {0.4,0.6,0.8,1.0}（65 歲起每年提 w × 65 歲財富，另加年金）；
      另加「攤提式」規則：每年消費 = 年金 + 現有財富 ÷ (95 − 年齡)（至少 5 年）。
  (3) 耗盡率分母 → 同時報：以出生世代為分母、以 65 歲存活者為分母、85 歲存活者在 85 歲時財富 < 0.05 的比例；缺口與遺產兩邊都報。
變體：A 基準（gamma=1）、B 中性效用（gamma=1）、C gamma=2。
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
    """65 歲起每年消費 = 年金 + w × 65 歲財富；工作期固定存 15%；股票比重 e"""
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
    """攤提式：消費 = 年金 + 現有財富 ÷ max(95−年齡, 5)；股票 e"""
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
    """把消費乘 (1+x) 後的平均一生效用（未含遺產，b=0 時等同 welfare）"""
    C = r["C"]
    tot = np.zeros(C.shape[1])
    for i in range(C.shape[0]):
        a = p.start + i
        ok = ~np.isnan(C[i])
        tot += np.where(ok, p.beta ** i * M.enjoyment(p, a) * M.util(p, np.where(ok, C[i], 1.0) * (1 + x)), 0)
    return tot.mean()


def ce_gain(p, r_dp, r_base):
    """基準策略每年消費要乘多少 (1+x) 才追上剩零的平均效用；回傳 x（可為負）"""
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
