"""
Global sensitivity (Latin hypercube): sample all uncalibrated parameters at once, and report "the share of draws in which each conclusion holds" and the parameter ranges at which it flips.
For education and research only; not investment advice. Exact solve, 22-year Taiwan sample, medical cost is the official average times a multiplier.
Parameter ranges (all assumed ranges, not estimates):
  gamma [1,4]; equity real-return shift level (arithmetic mean) [3%,9%]; annuity replacement rate [0.2,0.6]; minimum living consumption cmin [0.15,0.35];
  late-life enjoyment floor [0.3,1.0]; memory dividend [0,1]; out-of-pocket multiplier [0.5,2]; free-time discount lam [0,0.6];
  altruism weight b [0.3,1.0]; child youth bonus boost [0,2].
Conclusions (checked for every draw):
  C1 die-with-zero welfare > 4% rule; C2 die-with-zero depletion rate > 4% rule depletion rate; C3 annuitization share at 65 > 30% (fair price);
  C4 under flexible retirement the median wealth peak is at 45-60; C5 when early giving is possible, more than 50% give.
Usage: python -X utf8 -I sens_global.py [number of draws N, default 150]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
import die_with_zero_model as M
import die_with_zero_annuity as ann
import die_with_zero_labor as L
import calibrate_medical as cm
import long_sample as ls

SEED = int(os.environ.get('SENS_SEED','100'))
NAMES = ["gamma", "equity", "pension", "cmin", "floor", "memory", "med_mult", "lam", "b", "boost"]
LO = np.array([1.0, 0.03, 0.2, 0.15, 0.3, 0.0, 0.5, 0.0, 0.3, 0.0])
HI = np.array([4.0, 0.09, 0.6, 0.35, 1.0, 1.0, 2.0, 0.6, 1.0, 2.0])


def lhs(n, d, seed=0):
    rng = np.random.default_rng(seed)
    u = np.zeros((n, d))
    for j in range(d):
        u[:, j] = (rng.permutation(n) + rng.random(n)) / n
    return LO + u * (HI - LO)


def build(x):
    g, eq, pen, cmin, fl, mem, mm, lam, b, boost = x
    p = ls.make("短22年(2004-2025)", f"{eq:.5f}")
    m = cm.med_params(p.surv_table)
    return replace(p, gamma=g, pension=pen, cmin=cmin, health_floor=fl, memory=mem,
                   med_scale=m["med_scale"] * mm, med_work=m["med_work"] * mm, med_k=m["med_k"], med_sigma=0.0)


def job(a):
    idx, x = a
    g, eq, pen, cmin, fl, mem, mm, lam, b, boost = x
    out = dict(idx=idx)
    try:
        p = build(x)
        pol = M.DPPolicy(p, "dp")
        r = M.simulate(p, pol, seed=SEED); q = M.simulate(p, M.RuleOfThumb(p), seed=SEED)
        out["dw"] = float(r["welfare"].mean() - q["welfare"].mean())
        out["ex_dp"] = float(r["exhausted"].mean()); out["ex_rule"] = float(q["exhausted"].mean())
        ap = ann.AnnuityPolicy(p, 0.0, "a"); ra = ann.simulate_ann(p, ap, seed=SEED)
        out["alpha"] = float(ra["alpha"].mean())
        lp = L.LaborPolicy(p, lam=lam, mode="flex"); lr = L.simulate_labor(p, lp, seed=SEED)
        ages = np.arange(p.start, p.end); wmed = np.nanmedian(lr["W"], axis=1)
        out["wpeak"] = int(ages[int(np.nanargmax(wmed))])
        pg = replace(p, b=b, gift_b=b, gift_on=True, gift_boost=boost)
        rg = M.simulate(pg, M.DPPolicy(pg, "dp"), seed=SEED)
        out["give"] = float((rg["gifts"] > 0).mean())
        out["ok"] = True
    except Exception as e:
        out["ok"] = False; out["err"] = repr(e)
    return out


def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    X = lhs(N, len(NAMES), seed=2026)
    with ProcessPoolExecutor(max_workers=5) as ex:
        rows = list(ex.map(job, list(enumerate(X)), chunksize=1))
    good = [r for r in rows if r.get("ok")]
    print(f"樣本 {N}，成功 {len(good)}")
    idx = np.array([r["idx"] for r in good]); Xg = X[idx]
    dw = np.array([r["dw"] for r in good]); exd = np.array([r["ex_dp"] - r["ex_rule"] for r in good])
    al = np.array([r["alpha"] for r in good]); wp = np.array([r["wpeak"] for r in good]); gv = np.array([r["give"] for r in good])
    C = {"C1 剩零福利 > 4% 法則": dw > 0, "C2 剩零耗盡率 > 4% 法則": exd > 0, "C3 年金化比例 > 30%": al > 0.30,
         "C4 淨資產高峰在 45–60 歲（彈性退休）": (wp >= 45) & (wp <= 60), "C5 提早贈與者 > 50%": gv > 0.5}
    print("\n== 各結論成立的比例（在上述參數範圍內均勻取樣）==")
    for k, v in C.items():
        print(f"  {k}: {v.mean():.0%}（{int(v.sum())}/{len(v)}）")
    print(f"\n  福利差（DP−4%）：最小 {dw.min():+.2f}、中位數 {np.median(dw):+.2f}、最大 {dw.max():+.2f}")
    print(f"  耗盡率差（DP−4%）：最小 {exd.min():+.1%}、中位數 {np.median(exd):+.1%}、最大 {exd.max():+.1%}")
    print(f"  年金化比例：最小 {al.min():.0%}、中位數 {np.median(al):.0%}、最大 {al.max():.0%}")
    print(f"  財富高峰年齡：最小 {wp.min()}、中位數 {np.median(wp):.0f}、最大 {wp.max()}")
    print("\n== 各參數與結論指標的 Spearman 相關（絕對值越大越是主要驅動）==")
    metrics = {"福利差": dw, "耗盡率差": exd, "年金化比例": al, "財富高峰年齡": wp, "提早贈與比例": gv}
    print("  " + "參數".ljust(10) + "".join(m.rjust(12) for m in metrics))
    for j, nm in enumerate(NAMES):
        print("  " + nm.ljust(10) + "".join(f"{spearman(Xg[:, j], v):+12.2f}" for v in metrics.values()))
    print("\n== 結論依參數三分位的成立比例（低／中／高）==")
    for k, v in C.items():
        print(f"  [{k}]")
        for j, nm in enumerate(NAMES):
            q1, q2 = np.quantile(Xg[:, j], [1 / 3, 2 / 3])
            lo, mid, hi = Xg[:, j] <= q1, (Xg[:, j] > q1) & (Xg[:, j] <= q2), Xg[:, j] > q2
            pr = [v[m_].mean() if m_.any() else float("nan") for m_ in (lo, mid, hi)]
            if max(pr) - min(pr) >= 0.25:
                print(f"    {nm:<9}: {pr[0]:.0%} / {pr[1]:.0%} / {pr[2]:.0%}")
    np.savetxt(f"run_sens_global_samples_seed{SEED}.csv", np.column_stack([Xg, dw, exd, al, wp, gv]), delimiter=",",
               header=",".join(NAMES + ["dw", "ex_diff", "alpha", "wpeak", "give"]), comments="")
    for r in rows:
        if not r.get("ok"):
            print("失敗樣本", r["idx"], r.get("err"))


if __name__ == "__main__":
    main()
