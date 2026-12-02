"""
Test of book Rule 7, "time buckets" (exact solve, out-of-pocket medical cost at the official average). For education and research only; not investment advice.
Comparison: no time buckets (mu=0) versus a one-off experience every L years (L=5, 10, 20; K and experience utility scale in proportion to L).
Experience value multiplier mu: mu=1 is about "each unit of experience is worth 2.5 times ordinary consumption at the annual income level" (under log utility, spending an extra 0.5 of annual income adds about 0.405 utility, and the utility of an experience with K=0.5 is mu x enjoyment weight),
this is an assumption with no data to calibrate it, so 0.5, 1 and 2 are tested.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
import calibrate_medical as cm
import long_sample as ls
import die_with_zero_buckets as B

SAMPLES = {"22": "短22年(2004-2025)", "54": "長54年(1972-2025)"}


def make(sample, level):
    p = ls.make(SAMPLES[sample], level)
    m = cm.med_params(p.surv_table)
    return replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0)


def job(a):
    sample, level, L, mu = a
    p = make(sample, level)
    pol = B.BucketPolicy(p, L=L, mu=mu)
    r = B.simulate_buckets(p, pol, seed=100)
    nb = (p.end - p.start + L - 1) // L
    rates = []; offs = []
    for b in range(nb):
        a0 = p.start + b * L; a1 = min(a0 + L, p.end)
        idx = range(a0 - p.start, a1 - p.start)
        buys = sum(r["buys_by_age"][i] for i in idx)
        rates.append(buys / max(r["bucket_start_alive"].get(a0, 1), 1))
        tot = buys
        offs.append(sum(r["buys_by_age"][i] * (i - (a0 - p.start)) for i in idx) / max(tot, 1) / max(L - 1, 1))
    C, W = r["C"], r["W"]; i65 = p.retire - p.start
    return dict(key=a, rates=rates, offs=offs, bought=float(r["bought"].mean()), spent=float(r["spent"].mean()),
                ex=float(r["exhausted"].mean()), w65=float(np.nanmedian(W[i65])),
                c45=float(np.nanmedian(C[45 - p.start])), c65=float(np.nanmedian(C[i65])), c85=float(np.nanmedian(C[85 - p.start])),
                welfare=float(r["welfare"].mean()), bq=float(np.median(r["bq"])))


if __name__ == "__main__":
    tasks = []
    for sm in SAMPLES:
        for lv in ("0.05", "原始"):
            tasks.append((sm, lv, 10, 0.0))
            for L in (5, 10, 20):
                for mu in (0.5, 1.0, 2.0):
                    tasks.append((sm, lv, L, mu))
    with ProcessPoolExecutor(max_workers=5) as ex:
        res = {r["key"]: r for r in ex.map(job, tasks)}
    for sm in SAMPLES:
        for lv in ("0.05", "原始"):
            b0 = res[(sm, lv, 10, 0.0)]
            print(f"\n== 樣本 {sm} 年 | 股票水準 {lv} | 基準（沒有時間桶）: 耗盡率 {b0['ex']:.1%} | 65歲財富中位 {b0['w65']:.2f} | "
                  f"消費中位 45/65/85 歲 {b0['c45']:.2f}/{b0['c65']:.2f}/{b0['c85']:.2f} ==")
            for L in (5, 10, 20):
                for mu in (0.5, 1.0, 2.0):
                    r = res[(sm, lv, L, mu)]
                    print(f"  L={L:>2} mu={mu:<3}: 每人平均體驗 {r['bought']:.2f} 次（花 {r['spent']:.2f}）| 耗盡率 {r['ex']:.1%} ({r['ex']-b0['ex']:+.1%}) | "
                          f"65歲財富中位 {r['w65']:.2f} | 消費中位 45/65/85 {r['c45']:.2f}/{r['c65']:.2f}/{r['c85']:.2f}")
                    print("       各桶做體驗的人（占桶初存活者）: " + " ".join(f"{x:.0%}" for x in r["rates"]) +
                          " | 窗口內做的時間點（0=第一年,1=最後一年）: " + " ".join(f"{x:.2f}" for x in r["offs"]))
