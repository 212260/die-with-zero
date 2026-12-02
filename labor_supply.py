"""
Tests book Rule 8 (net-worth peak at ages 45-60) after adding labor supply. Exact solve, 22-year sample, official average medical cost. For education and research only; not investment advice.
Comparison: flexible (choose full-time / part-time / retired each year) versus fixed retirement at 65 (with the same free-time cost lam).
lam = discount on enjoyment capacity while working full-time (assumption); 0 = free time has no value.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
import calibrate_medical as cm
import long_sample as ls
import die_with_zero_labor as L

SAMPLES = {"22": "短22年(2004-2025)", "54": "長54年(1972-2025)"}


def make(sample, level, gamma):
    p = ls.make(SAMPLES[sample], level)
    m = cm.med_params(p.surv_table)
    return replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0, gamma=gamma)


def job(a):
    sample, level, gamma, lam, mode = a
    p = make(sample, level, gamma)
    pol = L.LaborPolicy(p, lam=lam, mode=mode)
    r = L.simulate_labor(p, pol, seed=100)
    ages = np.arange(p.start, p.end)
    K, W, C = r["K"], r["W"], r["C"]
    alive_share = lambda age, cond: float(np.mean(cond[age - p.start][K[age - p.start] >= 0])) if (K[age - p.start] >= 0).any() else float("nan")
    ret_age = []
    for j in range(K.shape[1]):
        idx = np.where(K[:, j] == 2)[0]
        ret_age.append(ages[idx[0]] if len(idx) else np.nan)
    ret_age = np.array(ret_age, float)
    wmed = np.nanmedian(W, axis=1)
    return dict(key=a, ret_med=float(np.nanmedian(ret_age)), ret_p10=float(np.nanpercentile(ret_age, 10)),
                ret_p90=float(np.nanpercentile(ret_age, 90)),
                ret_by={x: float(np.mean(K[x - p.start][K[x - p.start] >= 0] == 2)) for x in (50, 55, 60, 65)},
                part_by={x: float(np.mean(K[x - p.start][K[x - p.start] >= 0] == 1)) for x in (50, 55, 60, 65)},
                wpeak=int(ages[np.nanargmax(wmed)]), wmax=float(np.nanmax(wmed)), w_at={x: float(wmed[x - p.start]) for x in (45, 55, 65)},
                cpeak=int(ages[np.nanargmax(np.nanmedian(C, axis=1))]), ex=float(r["exhausted"].mean()),
                welfare=float(r["welfare"].mean()))


def main():
    tasks = []
    for sm in ("22",):
        for lv in ("0.05", "原始"):
            for g in (1.0, 4.0):
                for lam in (0.0, 0.2, 0.4, 0.6):
                    for mode in ("flex", "fixed"):
                        tasks.append((sm, lv, g, lam, mode))
    with ProcessPoolExecutor(max_workers=5) as ex:
        res = {r["key"]: r for r in ex.map(job, tasks)}
    for sm in ("22",):
        for lv in ("0.05", "原始"):
            for g in (1.0, 4.0):
                print(f"\n== 樣本 {sm} 年 | 股票水準 {lv} | gamma={g:.0f} ==")
                for lam in (0.0, 0.2, 0.4, 0.6):
                    f = res[(sm, lv, g, lam, "flex")]; x = res[(sm, lv, g, lam, "fixed")]
                    print(f"  lam={lam}: 固定65歲 → 財富高峰 {x['wpeak']} 歲 耗盡率 {x['ex']:.1%} | "
                          f"彈性 → 退休年齡中位數 {f['ret_med']:.0f}（P10 {f['ret_p10']:.0f}／P90 {f['ret_p90']:.0f}）；"
                          f"55歲已退休 {f['ret_by'][55]:.0%}、半職 {f['part_by'][55]:.0%}；60歲已退休 {f['ret_by'][60]:.0%}、半職 {f['part_by'][60]:.0%}；"
                          f"財富高峰 {f['wpeak']} 歲（{f['wmax']:.1f}）；耗盡率 {f['ex']:.1%}；福利增加（相對固定65歲） {f['welfare']-x['welfare']:+.3f}")


if __name__ == "__main__":
    main()
