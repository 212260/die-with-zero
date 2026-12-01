"""
年金價格貴的情況：附加成本 load = 15%、30%（0% 為公平價，已在 test_gamma_health.py 測過）
條件：官方死亡率與波動、股票實質報酬平均 5%、年金替代率 0.30。
有年金時請看「低消費占比」，不要看「耗盡率」（買年金會刻意把流動財富換掉）。
教育／研究用途，不構成投資建議。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dataclasses import replace
from die_with_zero_model import simulate, DPPolicy
import die_with_zero_annuity as ann
from test_gamma_health import setup


def low_share(r, p):
    Cl = r["C"][p.retire - p.start:]
    ok = ~np.isnan(Cl)
    return (Cl[ok] < 0.5).mean()


def main():
    p5 = setup(0.05)
    for g in (2.0, 4.0):
        for hf in (0.3, 1.0):
            p = replace(p5, gamma=g, health_floor=hf)
            print(f"=== gamma={g:.0f}  晚年享受下限={hf:.1f} ===", flush=True)
            r0 = simulate(p, DPPolicy(p, "dp"))
            print(f"  無年金           低消費占比={low_share(r0, p):5.1%}  85歲消費中位數={np.nanmedian(r0['C'][55]):.2f}", flush=True)
            for load in (0.15, 0.30):
                pol = ann.AnnuityPolicy(p, load, "a")
                r = ann.simulate_ann(p, pol)
                print(f"  load={load:.0%}  年金化比例={r['alpha'].mean():4.0%}（中位數 {np.median(r['alpha']):.0%}）  "
                      f"低消費占比={low_share(r, p):5.1%}  85歲消費中位數={np.nanmedian(r['C'][55]):.2f}  "
                      f"福利增加={r['welfare'].mean() - r0['welfare'].mean():+.3f}", flush=True)
            print(flush=True)


if __name__ == "__main__":
    main()
