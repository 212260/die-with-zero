"""Scenario comparison: pension fully indexed to inflation (baseline) vs a nominal, fixed-amount pension
eroded by 2% annual inflation after 65. Die-with-zero (b=0) DP policy re-solved for each scenario (nS=500 return scenarios),
5 seeds each; per-age percentiles are computed per seed and averaged over seeds. Survivors only.
Writes nominal_pension.png in the current directory (docs/nominal_pension.png is a copy) and prints a median table. Takes ~8 min (multiprocessing).
Note: when the pension's real value falls below cmin (0.25) the model still lets consumption sit at cmin (an unfunded gap), so the late-age
consumption of the nominal scenario is optimistic. Paired gaps with standard errors are in run_low_noise_rerun.txt.
For education and research only; not investment advice.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from multiprocessing import Pool
from die_with_zero_model import Params, DPPolicy, simulate, income

NS, SEEDS = 500, range(5)
SCEN = {"年金完全連動物價（基準）": {}, "名目年金，通膨 2%/年": dict(pension_infl=0.02)}

def job(args):
    k, s = args
    p = Params(nS=NS, solve_seed=s, **SCEN[k])
    r = simulate(p, DPPolicy(p, "A"), seed=s + 1)
    inc = np.array([income(p, a) for a in range(p.start, p.end)])
    return k, {n: np.array([np.nanpercentile(M, q, axis=1) for q in (25, 50, 75)])
               for n, M in (("W", r["W"]), ("C", r["C"]), ("S", inc[:, None] - r["C"]))}

if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    with Pool(10) as pool:
        out = pool.map(job, [(k, s) for k in SCEN for s in SEEDS])
    avg = {k: {n: np.mean([o[1][n] for o in out if o[0] == k], axis=0) for n in ("W", "C", "S")} for k in SCEN}
    p0 = Params(); x = np.arange(p0.start, p0.end)
    cols = ("tab:blue", "tab:red")
    fig, ax = plt.subplots(3, 1, figsize=(11, 10), sharex=True)
    for (k, kw), col in zip(SCEN.items(), cols):
        inc = np.array([income(Params(**kw), a) for a in x])
        for a, n in zip(ax, ("W", "C", "S")):
            q25, q50, q75 = avg[k][n]
            a.fill_between(x, q25, q75, color=col, alpha=.18)
            a.plot(x, q50, color=col, lw=2.2, label=k + "（中位數，帶為 P25–P75）")
        ax[1].plot(x, inc, color=col, lw=1.2, ls="--", label=k + " 年金/收入")
    for a, t in zip(ax, ("資產總額（期初）", "年消費（虛線＝收入/年金的實質值）", "年投資（淨儲蓄＝收入-消費；負值＝動用資產）")):
        a.axvline(p0.retire, color="gray", ls=":", lw=1)
        a.set_title(t, loc="left", fontsize=11); a.set_ylabel("單位：工作期年收入", fontsize=9)
        a.legend(loc="upper right", fontsize=8, frameon=False)
    ax[2].axhline(0, color="black", lw=.8); ax[2].set_xlabel("年齡"); ax[2].set_xlim(p0.start, p0.end - 1)
    fig.suptitle(f"年金是否抗通膨：剩零最佳路徑對照（b=0，{len(SEEDS)} 種子平均、nS={NS}，僅存活者，研究用途非建議）")
    plt.tight_layout(rect=(0, 0, 1, 0.97))
    plt.savefig("nominal_pension.png", dpi=130)

    ages = [60, 65, 70, 75, 80, 85, 90, 95, 99]
    print(f"== 分年齡的中位數，{len(SEEDS)} 種子平均（單位：年收入）==")
    print("年齡                        " + "  ".join(f"{a:>5}" for a in ages))
    for k, kw in SCEN.items():
        p = Params(**kw)
        for name, n in (("資產", "W"), ("消費", "C")):
            print(f"{k[:12]:<12}{name:<4}" + "  ".join(f"{avg[k][n][1][a - p.start]:5.2f}" for a in ages))
        print(f"{k[:12]:<12}年金實質" + "  ".join(f"{income(p, a):5.2f}" for a in ages))
    print("\n圖已存：nominal_pension.png")
