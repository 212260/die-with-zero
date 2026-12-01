"""房產作為晚年流動性（示範性）：house_age 歲年初把房產淨值 H（年收入倍數）轉成現金。H 與轉換年齡都是假設，沒有臺灣年齡別房產資料。
精確求解、22 年樣本、股票平移到 5%、官方平均醫療、gamma=1。看剩零策略的耗盡率、缺口。教育／研究用途。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import die_with_zero_model as M, num_validation as nv
def job(a):
    H, age = a
    p = nv.base(house_h=H, house_age=age)
    pol = M.DPPolicy(p, "dp"); v = []
    for s in (100, 101):
        r = M.simulate(p, pol, seed=s)
        v.append((r["exhausted"].mean(), (r["gap"] > 0).mean(), r["gap"].mean(), np.nanmedian(r["C"][85 - p.start]), r["bq"].mean()))
    return a, np.mean(v, 0)
if __name__ == "__main__":
    tasks = [(0.0, 75)] + [(H, ag) for H in (3.0, 6.0, 10.0) for ag in (65, 75, 85)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        for a, v in ex.map(job, tasks):
            print(f"房產 H={a[0]:>4.1f} 倍年收入、{a[1]} 歲轉現: 耗盡率 {v[0]:.1%} | 有缺口者 {v[1]:.1%} | 平均缺口 {v[2]:.2f} | 85歲消費中位 {v[3]:.2f} | 平均遺產 {v[4]:.2f}")
