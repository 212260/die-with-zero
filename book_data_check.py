"""
書第 3 章引用的美國實證資料與模型的對照（精確求解，22 年樣本，無年金化）。教育／研究用途，不構成投資建議。
書中引用（美國，非臺灣）：
  - BLS 消費者支出調查（2017）：戶長 55–64 歲年平均支出 6.5 萬、65–74 歲 5.5 萬、75 歲以上 4.2 萬美元
    → 相對 55–64 歲：1 : 0.85 : 0.65（書第 3 章，頁 46–47）。
  - EBRI（2018）：退休前資產 50 萬美元以上者，退休後約 20 年（或到離世）只花掉資產的中位數 11.8%；
    資產低於 20 萬者花掉約四分之一；有退休金者花 4%，沒有者 34%（書第 3 章，頁 45）。
模型對照：消費中位數 70 歲／60 歲、80 歲／60 歲；65 歲到 85 歲（存活者）財富中位數的減少比例。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
import die_with_zero_model as M
import calibrate_medical as cm
import long_sample as ls


def job(a):
    level, gamma, med = a
    p = ls.make("短22年(2004-2025)", level)
    if med:
        m = cm.med_params(p.surv_table)
        p = replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0)
    p = replace(p, gamma=gamma)
    r = M.simulate(p, M.DPPolicy(p, "dp"), seed=100)
    C, W = r["C"], r["W"]
    i = lambda x: x - p.start
    c60, c70, c80 = [np.nanmedian(C[i(x)]) for x in (60, 70, 80)]
    w65 = W[i(65)]; w85 = W[i(85)]
    alive85 = ~np.isnan(w85)
    # 到 85 歲仍存活者：花掉 65 歲財富的比例（個人層級再取中位數）
    ratio = (w65[alive85] - w85[alive85]) / np.maximum(w65[alive85], 1e-9)
    return dict(key=a, r70=c70 / c60, r80=c80 / c60, spent_med=float(np.median(np.clip(ratio, -5, 1))),
                w_ratio=float(np.nanmedian(w85) / np.nanmedian(w65)), c60=c60)


if __name__ == "__main__":
    tasks = [(l, g, m) for l in ("0.05", "原始") for g in (1.0, 4.0) for m in (False, True)]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(job, tasks))
    print("BLS（美國）：70 歲／60 歲 ≈ 0.85，80 歲／60 歲 ≈ 0.65；EBRI：高資產者 20 年約花 11.8% 的資產")
    for r in res:
        l, g, m = r["key"]
        print(f"股票 {l:>4} gamma={g:.0f} {'含醫療' if m else '無醫療'}: 消費中位 70/60 歲 {r['r70']:.2f}、80/60 歲 {r['r80']:.2f} | "
              f"65→85 歲存活者個人花掉財富的中位數比例 {r['spent_med']:.0%} | 財富中位數 85 歲／65 歲 {r['w_ratio']:.2f}")
