"""Scenario comparison with taxes (illustrative assumptions, NOT Taiwan's actual tax schedule):
  baseline (pre-tax) / 10% effective tax on working income / 10% income tax + 10% tax on positive investment gains.
Die-with-zero (b=0) DP policy re-solved for each scenario with nS=500 return scenarios; every scenario x seed (5 seeds) is solved and
simulated, the per-age median and P25/P75 are computed per seed, then averaged over seeds (single-seed levels are noisy: see run_low_noise_rerun.txt).
Amounts stay in multiples of GROSS working-life income, so after-tax income is below 1.0 in the tax scenarios.
Writes tax_scenarios.png in the current directory (docs/tax_scenarios.png is a copy) and prints a median table. Takes ~10 min (multiprocessing).
For education and research only; not investment advice.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from multiprocessing import Pool
from die_with_zero_model import Params, DPPolicy, simulate, income

NS, SEEDS = 500, range(5)
SCEN = {"稅前（基準）": {},
        "薪資稅 10%": dict(tax_work=0.10),
        "薪資稅 10% ＋ 投資獲利稅 10%": dict(tax_work=0.10, tax_gain=0.10)}

def job(args):
    k, s = args
    p = Params(nS=NS, solve_seed=s, **SCEN[k])
    r = simulate(p, DPPolicy(p, "A"), seed=s + 1)
    x = np.arange(p.start, p.end)
    inc = np.array([income(p, a) for a in x])
    out = {}
    for name, M in (("W", r["W"]), ("C", r["C"]), ("S", inc[:, None] - r["C"])):
        out[name] = np.array([np.nanpercentile(M, q, axis=1) for q in (25, 50, 75)])   # [3, ages]
    out["total"] = float(np.nanmedian(np.nansum(r["C"], axis=0)))
    return k, s, out

if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    with Pool(10) as pool:
        out = pool.map(job, [(k, s) for k in SCEN for s in SEEDS])
    avg = {k: {n: np.mean([o[2][n] for o in out if o[0] == k], axis=0) for n in ("W", "C", "S", "total")} for k in SCEN}
    p0 = Params(); x = np.arange(p0.start, p0.end)
    cols = ("tab:blue", "tab:orange", "tab:red")
    fig, ax = plt.subplots(3, 1, figsize=(11, 10), sharex=True)
    for k, col in zip(SCEN, cols):
        for a, n in zip(ax, ("W", "C", "S")):
            q25, q50, q75 = avg[k][n]
            a.plot(x, q50, color=col, lw=2.2, label=k + "（中位數）")
            a.fill_between(x, q25, q75, color=col, alpha=.10)
    for a, t in zip(ax, ("資產總額（期初）", "年消費", "年投資（淨儲蓄＝稅後收入-消費；負值＝動用資產）")):
        a.axvline(p0.retire, color="gray", ls=":", lw=1)
        a.set_title(t, loc="left", fontsize=11); a.set_ylabel("單位：稅前工作期年收入", fontsize=9)
        a.legend(loc="upper right", fontsize=8, frameon=False)
    ax[2].axhline(0, color="black", lw=.8); ax[2].set_xlabel("年齡"); ax[2].set_xlim(p0.start, p0.end - 1)
    fig.suptitle(f"稅務情境對照：剩零最佳路徑（b=0，{len(SEEDS)} 種子平均、nS={NS}，稅率為示意假設，僅存活者，研究用途非建議）")
    plt.tight_layout(rect=(0, 0, 1, 0.97))
    plt.savefig("tax_scenarios.png", dpi=130)

    ages = [30, 40, 50, 60, 65, 70, 80, 90]
    print(f"== 分年齡的中位數，{len(SEEDS)} 種子平均（單位：稅前年收入）==")
    print(f"{'情境':<22}" + "  ".join(f"{a:>5}" for a in ages))
    for k in SCEN:
        for name, n in (("資產", "W"), ("消費", "C")):
            print(f"{k:<20}{name:<2}" + "  ".join(f"{avg[k][n][1][a - p0.start]:5.2f}" for a in ages))
    print("\n壽命期間總消費（中位數，未折現，稅前年收入倍數；種子平均）：")
    for k in SCEN:
        print(f"{k:<20}{avg[k]['total']:6.1f}")
    print("\n圖已存：tax_scenarios.png")
