"""
When annuities are expensive: loading = 15%, 30% (0% is the fair price, already tested in test_gamma_health.py)
Conditions: official mortality and volatility, mean real equity return 5%, annuity replacement rate 0.30.
With an annuity, look at the "share of low consumption", not the "depletion rate" (buying an annuity deliberately converts liquid wealth).
For education and research only; not investment advice.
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
