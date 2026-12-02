"""Calibration check of hired-caregiver costs: NT$20,906-26,152 per month (compiled from the web, not an official source) / working-life annual income 760,632 -> annualized multiple. Compare the current 0.331 with a higher 0.413."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import die_with_zero_model as M, die_with_zero_ltc as L, calibrate_medical as cm, long_sample as ls
S = 760632
def job(cost):
    p = ls.make("短22年(2004-2025)", "0.05"); m = cm.med_params(p.surv_table)
    p = replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0, gamma=2.0)
    p = replace(p, ltc_h0=L.calibrate_ltc(p), ltc_cost=cost)
    pol = L.LTCPolicy(p, load=0.0); r = L.simulate_ltc(p, pol, seed=100)
    return cost, float(r["alpha"].mean()), float(r["exhausted"].mean()), float((r["gap"] > 0).mean()), float(r["gap"].mean())
if __name__ == "__main__":
    print("月 20,906 → 年化倍數", round(20906*12/S, 3), "；月 26,152 →", round(26152*12/S, 3))
    with ProcessPoolExecutor(max_workers=3) as ex:
        for c, al, ex_, sh, g in ex.map(job, [0.160, 0.331, 0.413]):
            print(f"ltc_cost={c:.3f}: gamma=2 年金化 {al:.0%} | 耗盡率 {ex_:.1%} | 有缺口 {sh:.1%} | 平均缺口 {g:.2f}")
