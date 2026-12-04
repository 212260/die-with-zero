"""Plot the median and percentile bands of simulated annual consumption by age:
die-with-zero (b=0, DP policy) vs the conventional 4% rule, baseline Params, survivors only.
Writes consumption_path.png in the current directory (docs/consumption_path.png is a copy) and prints a median table.
For education and research only; not investment advice.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from die_with_zero_model import Params, DPPolicy, RuleOfThumb, simulate

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

base = Params()
res = {
    "剩零 (b=0)": simulate(base, DPPolicy(base, "A")),
    "傳統 4% 法則": simulate(base, RuleOfThumb(base)),
}
x = np.arange(base.start, base.end)
fig, ax = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
for a, (k, col) in zip(ax, zip(res, ("tab:blue", "tab:red"))):
    C = res[k]["C"]
    p10, p25, p50, p75, p90 = (np.nanpercentile(C, q, axis=1) for q in (10, 25, 50, 75, 90))
    a.fill_between(x, p10, p90, color=col, alpha=.15, label="P10–P90")
    a.fill_between(x, p25, p75, color=col, alpha=.30, label="P25–P75")
    a.plot(x, p50, color=col, lw=2, label="中位數")
    a.axvline(base.retire, color="gray", ls=":", lw=1)
    a.set_title(k); a.set_xlabel("年齡"); a.legend()
ax[0].set_ylabel("年消費（單位：工作期年收入）")
fig.suptitle("模型最佳消費路徑 vs 4% 法則（僅存活者，研究用途非建議）")
plt.tight_layout()
plt.savefig("consumption_path.png", dpi=130)

ages = [35, 45, 55, 65, 75, 85, 95]
print("== 分年齡的中位數消費（單位：年收入）==")
print("年齡          " + "  ".join(f"{a:>5}" for a in ages))
for k in res:
    print(f"{k:<14}" + "  ".join(f"{np.nanmedian(res[k]['C'][a - base.start]):5.2f}" for a in ages))
print("\n圖已存：consumption_path.png")
