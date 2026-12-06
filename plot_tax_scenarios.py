"""Scenario comparison with taxes (illustrative assumptions, NOT Taiwan's actual tax schedule):
  baseline (pre-tax) / 10% effective tax on working income / 10% income tax + 10% tax on positive investment gains.
Die-with-zero (b=0) DP policy re-solved for each scenario, baseline Params otherwise, survivors only.
Amounts stay in multiples of GROSS working-life income, so after-tax income is below 1.0 in the tax scenarios.
Writes tax_scenarios.png in the current directory (docs/tax_scenarios.png is a copy) and prints a median table.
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

scen = {"稅前（基準）": Params(),
        "薪資稅 10%": Params(tax_work=0.10),
        "薪資稅 10% ＋ 投資獲利稅 10%": Params(tax_work=0.10, tax_gain=0.10)}
cols = ("tab:blue", "tab:orange", "tab:red")
res = {k: simulate(p, DPPolicy(p, "A")) for k, p in scen.items()}
p0 = Params()
x = np.arange(p0.start, p0.end)

fig, ax = plt.subplots(3, 1, figsize=(11, 10), sharex=True)
for (k, p), col in zip(scen.items(), cols):
    r = res[k]
    inc = np.array([income(p, a) for a in x])
    for a, M in zip(ax, (r["W"], r["C"], inc[:, None] - r["C"])):
        a.plot(x, np.nanmedian(M, axis=1), color=col, lw=2.2, label=k + "（中位數）")
        a.fill_between(x, np.nanpercentile(M, 25, axis=1), np.nanpercentile(M, 75, axis=1), color=col, alpha=.10)
for a, t in zip(ax, ("資產總額（期初）", "年消費", "年投資（淨儲蓄＝稅後收入-消費；負值＝動用資產）")):
    a.axvline(p0.retire, color="gray", ls=":", lw=1)
    a.set_title(t, loc="left", fontsize=11); a.set_ylabel("單位：稅前工作期年收入", fontsize=9)
    a.legend(loc="upper right", fontsize=8, frameon=False)
ax[2].axhline(0, color="black", lw=.8); ax[2].set_xlabel("年齡"); ax[2].set_xlim(p0.start, p0.end - 1)
fig.suptitle("稅務情境對照：剩零最佳路徑（b=0，稅率為示意假設，僅存活者，研究用途非建議）")
plt.tight_layout(rect=(0, 0, 1, 0.97))
plt.savefig("tax_scenarios.png", dpi=130)

ages = [30, 40, 50, 60, 65, 70, 80, 90]
print("== 分年齡的中位數（單位：稅前年收入）==")
print("年齡                          " + "  ".join(f"{a:>5}" for a in ages))
for k, p in scen.items():
    for name, M in (("資產", res[k]["W"]), ("消費", res[k]["C"])):
        print(f"{k:<16}{name:<4}" + "  ".join(f"{np.nanmedian(M[a - p.start]):5.2f}" for a in ages))
print("\n壽命期間總消費（中位數，未折現，稅前年收入倍數）：")
for k in scen:
    print(f"{k:<16}{np.nanmedian(np.nansum(res[k]['C'], axis=0)):6.1f}")
print("\n圖已存：tax_scenarios.png")
