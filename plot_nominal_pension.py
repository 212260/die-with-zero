"""Scenario comparison: pension fully indexed to inflation (baseline) vs a nominal, fixed-amount pension
eroded by 2% annual inflation after 65. Die-with-zero (b=0) DP policy re-solved for each scenario, baseline Params,
survivors only. Writes nominal_pension.png in the current directory (docs/nominal_pension.png is a copy) and prints a median table.
Note: when the pension's real value falls below cmin (0.25) the model still lets consumption sit at cmin (an unfunded gap), so the late-age
consumption of the nominal scenario is optimistic.
For education and research only; not investment advice.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from die_with_zero_model import Params, DPPolicy, simulate, income

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

scen = {"年金完全連動物價（基準）": Params(), "名目年金，通膨 2%/年": Params(pension_infl=0.02)}
cols = ("tab:blue", "tab:red")
res = {k: simulate(p, DPPolicy(p, "A")) for k, p in scen.items()}
p0 = Params()
x = np.arange(p0.start, p0.end)

fig, ax = plt.subplots(3, 1, figsize=(11, 10), sharex=True)
for (k, p), col in zip(scen.items(), cols):
    r = res[k]
    inc = np.array([income(p, a) for a in x])
    series = (r["W"], r["C"], inc[:, None] - r["C"])
    for a, M in zip(ax, series):
        a.fill_between(x, np.nanpercentile(M, 25, axis=1), np.nanpercentile(M, 75, axis=1), color=col, alpha=.18)
        a.plot(x, np.nanmedian(M, axis=1), color=col, lw=2.2, label=k + "（中位數，帶為 P25–P75）")
    ax[1].plot(x, inc, color=col, lw=1.2, ls="--", label=k + " 年金/收入")
for a, t in zip(ax, ("資產總額（期初）", "年消費（虛線＝收入/年金的實質值）", "年投資（淨儲蓄＝收入-消費；負值＝動用資產）")):
    a.axvline(p0.retire, color="gray", ls=":", lw=1)
    a.set_title(t, loc="left", fontsize=11); a.set_ylabel("單位：工作期年收入", fontsize=9)
    a.legend(loc="upper right", fontsize=8, frameon=False)
ax[2].axhline(0, color="black", lw=.8); ax[2].set_xlabel("年齡"); ax[2].set_xlim(p0.start, p0.end - 1)
fig.suptitle("年金是否抗通膨：剩零最佳路徑對照（b=0，僅存活者，研究用途非建議）")
plt.tight_layout(rect=(0, 0, 1, 0.97))
plt.savefig("nominal_pension.png", dpi=130)

ages = [60, 65, 70, 75, 80, 85, 90, 95, 99]
print("== 分年齡的中位數（單位：年收入）==")
print("年齡                     " + "  ".join(f"{a:>5}" for a in ages))
for k, p in scen.items():
    for name, M in (("資產", res[k]["W"]), ("消費", res[k]["C"])):
        print(f"{k[:12]:<12}{name:<4}" + "  ".join(f"{np.nanmedian(M[a - p.start]):5.2f}" for a in ages))
    print(f"{k[:12]:<12}年金實質" + "  ".join(f"{income(p, a):5.2f}" for a in ages))
print("\n圖已存：nominal_pension.png")
