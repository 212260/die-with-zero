"""Age structure of the model's disability rate vs Taiwan surveys (2013 National Health Interview Survey: 65-74 7.0%, 75-84 21.6%, 85+ 44.2%; 2010 Long-Term Care Needs Survey 7.29% -> 85+ 48.59%)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dataclasses import replace
import die_with_zero_model as M, die_with_zero_ltc as L, calibrate_real as cr
if __name__ == "__main__":
    base = M.Params(); q, _, _ = cr.build_mortality(base); p = replace(base, surv_table=q)
    for k in (0.04, 0.06, 0.08, 0.10, 0.12):
        pk = replace(p, ltc_k=k); h0 = L.calibrate_ltc(pk); pk = replace(pk, ltc_h0=h0)
        pr, g, _ = L.cohort_prevalence(pk)
        print(f"k={k:.2f} h0={h0:.4f} 整體 {pr:.1%} | 65-74 {g['65-74']:.1%} 75-84 {g['75-84']:.1%} 85+ {g['85+']:.1%}")
    print("現行 k =", p.ltc_k)
