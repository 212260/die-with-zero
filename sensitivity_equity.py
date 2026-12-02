"""
Sensitivity: "shift" the mean real equity return of the official sample to different levels (keeping volatility, fat tails and correlation with bonds),
and see how the "die with zero" policy and the annuity choice change. For education and research only; not investment advice.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dataclasses import replace
from die_with_zero_model import Params, DPPolicy, RuleOfThumb, simulate
import die_with_zero_annuity as ann
import calibrate_real as cr


def line(name, r, p):
    Cl = r["C"][p.retire - p.start:]
    ok = ~np.isnan(Cl)
    print(f"{name:<30} 福利={r['welfare'].mean():7.2f}  遺產中位數={np.median(r['bq']):6.2f}  "
          f"耗盡率={r['exhausted'].mean():5.1%}  低消費占比={(Cl[ok] < 0.5).mean():5.1%}  "
          f"65歲消費={np.nanmedian(r['C'][35]):4.2f}  85歲消費={np.nanmedian(r['C'][55]):4.2f}")


def main():
    base = Params()
    q, _, _ = cr.build_mortality(base)
    rets = cr.build_returns()
    eq = np.array([x[1] for x in rets]); bd = np.array([x[2] for x in rets])
    pension = round(19312 * 12 / 760632, 2)
    print(f"官方樣本股票實質報酬平均 {eq.mean():.2%}，標準差 {eq.std(ddof=1):.2%}；以下把平均平移到指定水準\n")
    for target in (0.03, 0.05, 0.07, 0.09):
        shift = eq.mean() - target
        hist = np.column_stack([1 + eq - shift, 1 + bd])
        p = replace(base, surv_table=q, hist=hist, pension=pension)
        print(f"== 股票實質報酬平均 = {target:.0%} ==")
        pol = DPPolicy(p, "dp")
        line("剩零 DP", simulate(p, pol), p)
        line("傳統 4% 法則", simulate(p, RuleOfThumb(p)), p)
        line("剩零 DP（多活 5 年）", simulate(p, pol, shift=5.0), p)
        if target in (0.03, 0.05):
            for load in (0.0, 0.15):
                ap = ann.AnnuityPolicy(p, load, "a")
                r = ann.simulate_ann(p, ap)
                line(f"可買年金 load={load:.0%}", r, p)
                print(f"    -> 65 歲平均年金化比例 = {r['alpha'].mean():.0%}")
        print()


if __name__ == "__main__":
    main()
