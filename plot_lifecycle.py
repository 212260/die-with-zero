"""Plot the die-with-zero (b=0, DP policy) life-cycle picture: wealth, annual consumption and
annual net investment (saving = income - consumption; negative = drawdown) by age, with life stages marked.
Baseline Params, survivors only. Writes lifecycle_stages.png in the current directory
(docs/lifecycle_stages.png is a copy) and prints a median table.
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

p = Params()
r = simulate(p, DPPolicy(p, "A"))
x = np.arange(p.start, p.end)
inc = np.array([income(p, a) for a in x])
C, W = r["C"], r["W"]
S = inc[:, None] - C                      # net investment flow: income - consumption (excl. market returns)

def band(M):
    return [np.nanpercentile(M, q, axis=1) for q in (10, 25, 50, 75, 90)]

wp = band(W)
peak_age = int(x[np.nanargmax(wp[2])])                     # age at which median wealth peaks
flip_age = int(x[np.where(np.nanmedian(S, axis=1) < 0)[0][0]])   # median net investment turns negative
cmin_age = int(x[np.where(np.nanmedian(C, axis=1) <= p.pension + 1e-6)[0][0]])  # median consumption falls to pension floor

fig, ax = plt.subplots(3, 1, figsize=(11, 10), sharex=True)
col = "tab:blue"
panels = [
    (W, "資產總額（期初）", "單位：工作期年收入"),
    (C, "年消費", "單位：工作期年收入"),
    (S, "年投資（淨儲蓄＝收入-消費；負值＝動用資產）", "單位：工作期年收入"),
]
for a, (M, title, yl) in zip(ax, panels):
    p10, p25, p50, p75, p90 = band(M)
    a.fill_between(x, p10, p90, color=col, alpha=.12, label="P10–P90")
    a.fill_between(x, p25, p75, color=col, alpha=.28, label="P25–P75")
    a.plot(x, p50, color=col, lw=2.2, label="中位數")
    a.axvline(p.retire, color="gray", ls=":", lw=1)
    a.axvline(flip_age, color="gray", ls=":", lw=1)
    a.set_title(title, loc="left", fontsize=11); a.set_ylabel(yl, fontsize=9)
ax[1].plot(x, inc, color="tab:green", lw=1.5, ls="--", label="收入（薪資／年金）")
ax[2].axhline(0, color="black", lw=.8)
for a in ax:
    a.legend(loc="upper left", fontsize=8, ncol=4, frameon=False)

# stage shading and labels
stages = [(p.start, flip_age, "累積期\n收入>消費，淨投入資產", "#e8f1fa"),
          (flip_age, p.retire, "高原期\n消費>收入，靠報酬推資產到高峰", "#fdf3df"),
          (p.retire, cmin_age, "提領期\n靠資產＋年金，邊花邊降", "#fbe6e6"),
          (cmin_age, p.end, "尾段\n資產歸零，僅靠年金", "#eeeeee")]
for lo, hi, lab, c in stages:
    for a in ax:
        a.axvspan(lo, hi, color=c, alpha=.6, zorder=0)
    ax[0].text((lo + hi) / 2, 1.12, lab, transform=ax[0].get_xaxis_transform(),
               ha="center", va="bottom", fontsize=8.5)
ax[2].set_xlabel("年齡")
ax[2].set_xlim(p.start, p.end - 1)
fig.suptitle("剩零模型的生命週期理想路徑：資產、消費、投資（b=0，僅存活者，研究用途非建議）", y=0.995)
plt.tight_layout(rect=(0, 0, 1, 0.95))
plt.savefig("lifecycle_stages.png", dpi=130)

ages = [30, 40, 50, 60, 65, 70, 80, 90, 99]
print(f"中位數資產高峰年齡 = {peak_age}；中位數年投資轉負年齡 = {flip_age}；中位數消費降到年金水位年齡 = {cmin_age}")
print("== 分年齡的中位數（單位：年收入）==")
print("年齡      " + "  ".join(f"{a:>6}" for a in ages))
for name, M in (("資產", W), ("消費", C), ("年投資", S)):
    print(f"{name:<8}" + "  ".join(f"{np.nanmedian(M[a - p.start]):6.2f}" for a in ages))
print("\n圖已存：lifecycle_stages.png")
