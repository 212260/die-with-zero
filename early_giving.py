"""
書中規則 5「提早給子女」的檢驗（精確求解）。教育／研究用途，不構成投資建議。

設定：
  父母有利他動機：遺產與贈與的效用 = b × 子女價值倍數 × log(1 + 金額)；b = gift_b，遺產權重 p.b 設成同一個數，才公平。
  子女出生時父母 32 歲（假設）；贈與窗口為子女 26–35 歲，即父母 58–67 歲，窗口內每年可把 0/5/10/20/30/50% 的財富贈與。
  子女價值倍數 phi：子女 26 歲以前 1+boost，45 歲以後 1（假設，boost 是關鍵未知數）；遺產視為 phi=1（假設遺產多半在子女 45 歲以後才到）。
比較：
  只留遺產（gift_on=False） vs 可提早贈與（gift_on=True）。福利 = 自己消費效用 + 遺產效用 + 贈與效用（折現）。
重點：提早給要有「子女多領到的錢更值錢」（boost>0）才划算；找出臨界值。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, simulate
import calibrate_medical as cm
import long_sample as ls

SAMPLES = {"22": "短22年(2004-2025)", "54": "長54年(1972-2025)"}
BOOSTS = (0.0, 0.25, 0.5, 1.0, 2.0)
BS = (0.3, 1.0)


def make(sample, level, med, b, gift, boost):
    p = ls.make(SAMPLES[sample], level)
    if med:
        m = cm.med_params(p.surv_table)
        p = replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0)
    return replace(p, b=b, gift_b=b, gift_on=gift, gift_boost=boost)


def job(a):
    sample, level, med, b, gift, boost = a
    p = make(*a)
    pol = DPPolicy(p, "dp")
    r = simulate(p, pol, seed=100)
    i65 = p.retire - p.start
    tot = r["welfare"] + r["gift_u"] + r["bq_u"]
    return dict(key=a, total=float(tot.mean()), own=float(r["welfare"].mean()), gu=float(r["gift_u"].mean()),
                bu=float(r["bq_u"].mean()), gifts=float(r["gifts"].mean()), share=float((r["gifts"] > 0).mean()),
                gift_age=float(np.nanmean(r["gift_age"])) if np.isfinite(r["gift_age"]).any() else float("nan"),
                w65=float(np.nanmedian(r["W"][i65])), ex=float(r["exhausted"].mean()),
                bq_mean=float(r["bq"].mean()), bq_med=float(np.median(r["bq"])),
                c85=float(np.nanmedian(r["C"][85 - p.start])), c60=float(np.nanmedian(r["C"][60 - p.start])))


def main():
    tasks = []
    for sm in SAMPLES:
        for lv in ("0.05", "原始"):
            for med in (False, True):
                for b in BS:
                    tasks.append((sm, lv, med, b, False, 0.0))
                    for bo in BOOSTS:
                        tasks.append((sm, lv, med, b, True, bo))
    with ProcessPoolExecutor(max_workers=5) as ex:
        res = {r["key"]: r for r in ex.map(job, tasks)}
    for sm in SAMPLES:
        for lv in ("0.05", "原始"):
            for med in (False, True):
                for b in BS:
                    base = res[(sm, lv, med, b, False, 0.0)]
                    print(f"\n== 樣本 {sm} 年 | 股票水準 {lv} | {'含醫療' if med else '無醫療'} | b={b} ==")
                    print(f"  只留遺產：總福利 {base['total']:.3f}（自己 {base['own']:.3f} + 遺產 {base['bu']:.3f}）| 平均遺產 {base['bq_mean']:.2f} | "
                          f"65歲財富中位 {base['w65']:.2f} | 耗盡率 {base['ex']:.1%}")
                    for bo in BOOSTS:
                        r = res[(sm, lv, med, b, True, bo)]
                        print(f"  boost={bo:<4}: 福利增加 {r['total']-base['total']:+.4f} | 自己消費效用 {r['own']-base['own']:+.4f} | 平均贈與 {r['gifts']:.2f} | "
                              f"有贈與者 {r['share']:.0%} | 贈與時平均父母年齡 {r['gift_age']:.1f} | 65歲財富中位 {r['w65']:.2f} | 耗盡率 {r['ex']:.1%} | 平均遺產 {r['bq_mean']:.2f}")


if __name__ == "__main__":
    main()
