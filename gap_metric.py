"""
缺口指標：付完醫療（與長照）後，手頭資源連最低生活消費 cmin 都付不起的缺口。教育／研究用途，不構成投資建議。
原本這部分由安全網或家人「靜默吸收」，耗盡率看不到；這裡量化：
  有缺口的人占比、缺口總額的平均／P90（年收入倍數）、有缺口的存活年數占比。
缺口 = max(cmin - (財富 + 當年收入 + 年金 - 醫療 - 照護), 0)，逐年加總（未折現）。
情境：無醫療、官方平均醫療、官方醫療＋sigma=1、官方醫療＋長照（官方自付 0.160、外看全額 0.331）。
精確求解、剩零策略、年金替代率 0.30。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
import die_with_zero_model as M
import die_with_zero_ltc as L
import calibrate_medical as cm
import long_sample as ls
from ltc_rerun import COST

SAMPLES = {"22": "短22年(2004-2025)", "54": "長54年(1972-2025)"}


def job(a):
    sm, lv, scen = a
    p = ls.make(SAMPLES[sm], lv)
    if scen != "無醫療":
        m = cm.med_params(p.surv_table)
        p = replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"],
                    med_sigma=1.0 if scen == "官方醫療+sigma1" else 0.0)
    if scen.startswith("長照"):
        p = replace(p, ltc_h0=L.calibrate_ltc(p), ltc_cost=COST["官方自付" if "官方" in scen else "外看全額"])
        pol = L.LTCPolicy(p); r = L.simulate_ltc(p, pol, seed=100)
        yrs = r["C"].shape[0]
    else:
        pol = M.DPPolicy(p, "dp"); r = M.simulate(p, pol, seed=100)
    gap = r["gap"]; alive_years = np.sum(~np.isnan(r["C"]), axis=0)
    return a, dict(share=float((gap > 0).mean()), mean=float(gap.mean()), p90=float(np.percentile(gap, 90)),
                   mean_pos=float(gap[gap > 0].mean()) if (gap > 0).any() else 0.0,
                   yrs=float(r["gap_years"].sum() / alive_years.sum()), ex=float(r["exhausted"].mean()))


if __name__ == "__main__":
    scens = ["無醫療", "官方醫療", "官方醫療+sigma1", "長照官方自付", "長照外看全額"]
    tasks = [(sm, lv, sc) for sm in SAMPLES for lv in ("0.05", "原始") for sc in scens]
    with ProcessPoolExecutor(max_workers=3) as ex:
        res = dict(ex.map(job, tasks))
    for sm in SAMPLES:
        for lv in ("0.05", "原始"):
            print(f"\n== 樣本 {sm} 年 | 股票水準 {lv} ==")
            for sc in scens:
                v = res[(sm, lv, sc)]
                print(f"  {sc:<14}: 有缺口 {v['share']:5.1%} | 平均缺口 {v['mean']:.2f}（有缺口者平均 {v['mean_pos']:.2f}、P90 {v['p90']:.2f}）年收入倍數 | "
                      f"有缺口的存活年數占比 {v['yrs']:.1%} | 耗盡率 {v['ex']:.1%}")
