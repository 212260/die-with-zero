"""安全網納入決策的變體（教育／研究用途，不構成投資建議）。22 年樣本、股票平移到算術 5%、官方平均醫療、精確求解、年金替代率 0.30、無年金化。
原模型：手頭現金不足最低生活消費 cmin 時，缺口由安全網免費補足，而且缺口不進決策（最佳策略不會為了避免缺口而多存）。
變體：缺口進入效用。每年缺口 gap = max(cmin − 付完醫療後的手頭現金, 0)，效用扣 kappa × gap（kappa 是每單位缺口的效用成本，
  kappa = 0 即原模型；kappa ≈ cmin 處的邊際效用（gamma=1 時約 1/cmin × 享受權重）相當於『安全網補的錢對你沒有價值』；kappa 更大 = 領補助另有汙名或審查成本）。
  求解把懲罰放進醫療衝擊的期望（DP 會為了避免缺口多存）；模擬的福利一律扣同樣的懲罰，所以 DP、4% 法則、攤提式都用同一個含懲罰的效用比較。
比較：DP(kappa)（知道缺口有代價）、DP(0)（照原模型，不知道）、4% 法則、最佳攤提式（股票 60%／100% 擇優）。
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
