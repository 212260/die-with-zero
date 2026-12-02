"""Code-issue checks (concerns raised by the committee's code reviewer on 2026-11-30). For education and research only; not investment advice. 22-year sample, equity 5%, official average medical cost, exact solve.
  A. Solve/simulate reconciliation: does the simulated average welfare (including bequest utility) equal the DP's V(w0)? With b>0 it includes bequest utility (bq_u was fixed on 2026-11-30 to discount one extra period).
  B. wmax hitting the cap: the share of person-years in the simulation with wealth above the grid cap wmax.
  C. G_GRID cap of 2.0: the share with annual annuity payment g above 2.0 after buying at 65; how much the annuitization share and depletion rate change when G_GRID is extended to 3 and 5.
  D. Consumption-grid resolution: V(w0) and simulation differences between nC=60 and 180.
  E. LTC annuity pricing: F uses healthy-person mortality; compare with the fair F of the cohort at 65 (including the higher mortality of the disabled).
"""
import os, sys, inspect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import die_with_zero_model as M
import die_with_zero_annuity as ann
import die_with_zero_ltc as ltc
import num_validation as nv

# Have solve keep V (used only in this file; the original file is not modified)
_src = inspect.getsource(M.solve).replace("solve.last_gpol = gpol", "solve.last_gpol = gpol; solve.last_V = V")
exec(_src, M.__dict__)


def V0_and_sim(p, seed=100, n=100000):
    pol = M.DPPolicy(p, "dp")
    V0 = float(np.interp(p.w0, pol.Wg, M.solve.last_V))
    r = M.simulate(p, pol, n=n, seed=seed)
    return V0, r, pol


def job_A(a):
    g, b, nC = a
    p = replace(nv.base(), gamma=g, b=b, nC=nC)
    V0, r, _ = V0_and_sim(p)
    beta = p.beta
    bq = r["bq_u"].mean()          # the model now discounts one extra period (beta ** (death_age - start + 1))
    w = r["welfare"].mean()
    se = r["welfare"].std() / np.sqrt(len(r["welfare"]))
    return ("A", a, dict(V0=V0, welfare=w, se=se, bq=bq, tot=w + bq))


def job_B(g):
    p = replace(nv.base(), gamma=g)
    pol = M.DPPolicy(p, "dp"); r = M.simulate(p, pol, n=20000, seed=100)
    W = r["W"]; ok = ~np.isnan(W)
    return ("B", g, dict(wmax=p.wmax, max=float(np.nanmax(W)), p_half=float((W[ok] >= 0.5 * p.wmax).mean()),
                         p_over=float((W[ok] >= p.wmax).mean()), ever_over=float(np.nanmax(W, axis=0).__ge__(p.wmax).mean()),
                         p99=float(np.nanpercentile(W[ok], 99))))


def _ann(p, grid):
    ann.G_GRID = np.array(grid)
    pol = ann.AnnuityPolicy(p, 0.0, "a")
    r = ann.simulate_ann(p, pol, seed=100)
    return r


def job_C(a):
    g, ext = a
    p = replace(nv.base(), gamma=g)
    grid = list(ann.G_GRID) + ([3.0, 5.0] if ext else [])
    r = _ann(p, grid)
    gg = r["g"]
    return ("C", a, dict(alpha=float(r["alpha"].mean()), full=float((r["alpha"] >= 0.95).mean()),
                         g_gt2=float((gg > 2.0).mean()), g_gt12=float((gg > 1.2).mean()), g_max=float(gg.max()),
                         ex=float(r["exhausted"][r["alive65"]].mean()), wel=float(r["welfare"].mean())))


def job_E(_):
    p = nv.base(ltc_cost=0.16, ltc_mort=2.0)
    h0 = ltc.calibrate_ltc(p)
    p = replace(p, ltc_h0=h0)
    F_healthy = ann.annuity_factor(p, 0.0)
    mb = float(p.hist[:, 1].mean() - 1)
    h, d = 1.0, 0.0; F = 0.0
    for k, a in enumerate(range(p.retire, p.end)):
        F += (h + d) / (1 + mb) ** k
        s0 = M.surv(p, a); s1 = s0 ** p.ltc_mort; hz = ltc.ltc_h(p, a)
        h, d = h * s0 * (1 - hz), d * s1 + h * s0 * hz
    return ("E", 0, dict(F_healthy=F_healthy, F_cohort=F, h0=h0))


def run(t):
    return {"A": job_A, "B": job_B, "C": job_C, "E": job_E}[t[0]](t[1])


if __name__ == "__main__":
    tasks = [("E", 0)] + [("B", g) for g in (1.0, 2.0, 4.0)] +             [("A", (g, b, 60)) for g in (1.0, 2.0) for b in (0.0, 0.3)] + [("A", (2.0, 0.0, 180)), ("A", (2.0, 0.3, 180))] +             [("C", (g, e)) for g in (2.0, 4.0) for e in (False, True)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(run, tasks))
    print("== A. 求解 V(w0) 對模擬（n=100000，種子 100）==")
    for k, a, v in res:
        if k == "A":
            g, b, nC = a
            print(f"  gamma={g} b={b} nC={nC}: V(w0)={v['V0']:.3f} | 福利={v['welfare']:.3f}（SE {v['se']:.3f}）+ 遺產效用 {v['bq']:.3f} → 合計 {v['tot']:.3f}（差 {v['tot']-v['V0']:+.3f}）")
    print("\n== D. 消費格解析度：nC 60 → 180 的 V(w0) 變動 ==")
    A = {a: v for k, a, v in res if k == "A"}
    for (g, b, nC), v in A.items():
        if nC == 180:
            v0 = A[(g, b, 60)]["V0"]
            print(f"  gamma={g} b={b}: V(w0) {v0:.3f} → {v['V0']:.3f}（{v['V0']-v0:+.3f}，{(v['V0']-v0)/abs(v0):+.3%}）")
    print("\n== B. wmax 觸頂（模擬財富）==")
    for k, g, v in res:
        if k == "B":
            print(f"  gamma={g}: wmax={v['wmax']:.0f}；財富最大 {v['max']:.1f}、P99 {v['p99']:.1f}；人年中財富>=wmax/2 {v['p_half']:.2%}、>=wmax {v['p_over']:.3%}；曾經>=wmax 的人 {v['ever_over']:.2%}")
    print("\n== C. G_GRID 上限 2.0（公平價年金，22 年樣本）==")
    for k, a, v in res:
        if k == "C":
            print(f"  gamma={a[0]} {'延伸到 3、5' if a[1] else '現行(上限 2.0)'}: 年金化比例（65歲存活者）{v['alpha']:.1%}、全買 {v['full']:.1%}、g>1.2 者 {v['g_gt12']:.1%}、g>2.0 者 {v['g_gt2']:.1%}、g 最大 {v['g_max']:.2f}、耗盡率 {v['ex']:.1%}、福利 {v['wel']:.3f}")
    print("\n== E. 長照年金公平價：F 健康死亡率 vs 65 歲同期群 ==")
    for k, a, v in res:
        if k == "E":
            print(f"  F（健康死亡率，現行）{v['F_healthy']:.2f}；F（同期群含失能者）{v['F_cohort']:.2f}；現行高估 {v['F_healthy']/v['F_cohort']-1:+.1%}（ltc_h0={v['h0']:.4f}）")
