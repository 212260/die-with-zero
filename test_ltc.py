"""Calibration and sanity checks of the LTC module"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dataclasses import replace
import numpy as np
import med_rerun as m
import die_with_zero_ltc as L

if __name__ == "__main__":
    p = m.make("官方平均", 0.05)
    h0 = L.calibrate_ltc(p); p = replace(p, ltc_h0=h0)
    pr, grp, dis = L.cohort_prevalence(p)
    print(f"h0={h0:.4f} 65歲以上平均失能率={pr:.2%} 分齡={ {k: round(v, 3) for k, v in grp.items()} } 每人平均失能年數={dis:.2f}")
    p1 = replace(p, ltc_cost=0.16)
    t = time.time(); pol = L.LTCPolicy(p1); r = L.simulate_ltc(p1, pol)
    print(f"DP {time.time()-t:.1f}s 耗盡率={r['exhausted'].mean():.1%} 曾失能={r['ever'].mean():.1%} "
          f"平均失能年數={r['dis_years'].mean():.2f} 照護費付不出來占失能年數={r['short_years'].sum()/max(r['dis_years'].sum(),1):.1%}")
    q = L.simulate_ltc(p1, L.RuleOfThumb(p1))
    print(f"4%法則耗盡率={q['exhausted'].mean():.1%} 福利差={r['welfare'].mean()-q['welfare'].mean():+.2f}")
    t = time.time(); ap = L.LTCPolicy(p1, 0.0); ra = L.simulate_ltc(p1, ap)
    print(f"年金 {time.time()-t:.1f}s 年金化比例={ra['alpha'].mean():.0%}")
    p0 = replace(p, ltc_cost=0.0, ltc_h0=0.0)
    r0 = L.simulate_ltc(p0, L.LTCPolicy(p0))
    print(f"檢查：長照關閉時耗盡率={r0['exhausted'].mean():.1%}（應約 61.9%，等於第 9 節官方平均）")
