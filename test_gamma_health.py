"""
Tests two key assumptions:
  (1) Risk aversion gamma (1=log, 2, 4)
  (2) Late-life enjoyment-capacity floor health_floor (0.3 = original assumption of a large late-life decline, 0.6, 1.0 = no decline at all)
Other: official mortality, volatility of the official sample, mean real equity return shifted to 5% (plus an extreme combination at 3%), annuity replacement rate 0.30.
Note: "welfare" is not comparable across gamma; look at behavioral indicators (depletion rate, consumption, annuitization share).
For education and research only; not investment advice.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dataclasses import replace
from die_with_zero_model import Params, DPPolicy, RuleOfThumb, simulate
import die_with_zero_annuity as ann
import calibrate_real as cr


def row(tag, r, p):
    Cl = r["C"][p.retire - p.start:]
    ok = ~np.isnan(Cl)
    print(f"{tag:<26} 耗盡率={r['exhausted'].mean():5.1%}  低消費占比={(Cl[ok] < 0.5).mean():5.1%}  "
          f"消費中位數 45/65/75/85/95歲={np.nanmedian(r['C'][15]):.2f}/{np.nanmedian(r['C'][35]):.2f}/"
          f"{np.nanmedian(r['C'][45]):.2f}/{np.nanmedian(r['C'][55]):.2f}/{np.nanmedian(r['C'][65]):.2f}  "
          f"遺產中位數={np.median(r['bq']):.2f}", flush=True)


def setup(target):
    base = Params()
    q, _, _ = cr.build_mortality(base)
    rets = cr.build_returns()
    eq = np.array([x[1] for x in rets]); bd = np.array([x[2] for x in rets])
    hist = np.column_stack([1 + eq - (eq.mean() - target), 1 + bd])
    return replace(base, surv_table=q, hist=hist, pension=0.30)


def main():
    p5 = setup(0.05)
    print("傳統 4% 法則（參考，與 gamma 無關）：")
    row("  4% 法則 @5%", simulate(p5, RuleOfThumb(p5)), p5)
    print()
    for g in (1.0, 2.0, 4.0):
        for hf in (0.3, 0.6, 1.0):
            p = replace(p5, gamma=g, health_floor=hf)
            print(f"=== gamma={g:.0f}  晚年享受能力下限={hf:.1f}  （股票 5%）===", flush=True)
            pol = DPPolicy(p, "dp")
            r0 = simulate(p, pol)
            row("  剩零 DP（無年金）", r0, p)
            ap = ann.AnnuityPolicy(p, 0.0, "a")
            ra = ann.simulate_ann(p, ap)
            row("  可買年金 load=0%", ra, p)
            gain = ra["welfare"].mean() - r0["welfare"].mean()
            print(f"    -> 65 歲平均年金化比例={ra['alpha'].mean():.0%}（中位數 {np.median(ra['alpha']):.0%}），"
                  f"年金帶來的福利增加={gain:+.3f}", flush=True)
            print()
    # extreme combination + lower return
    p3 = replace(setup(0.03), gamma=4.0, health_floor=1.0)
    print("=== 極端組合：gamma=4、晚年不衰退、股票 3% ===", flush=True)
    pol = DPPolicy(p3, "dp"); r0 = simulate(p3, pol)
    row("  剩零 DP（無年金）", r0, p3)
    row("  4% 法則", simulate(p3, RuleOfThumb(p3)), p3)
    ap = ann.AnnuityPolicy(p3, 0.0, "a"); ra = ann.simulate_ann(p3, ap)
    row("  可買年金 load=0%", ra, p3)
    print(f"    -> 65 歲平均年金化比例={ra['alpha'].mean():.0%}，福利增加={ra['welfare'].mean() - r0['welfare'].mean():+.3f}")


if __name__ == "__main__":
    main()
