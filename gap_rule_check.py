"""補測：4% 法則的缺口指標（委員會指出缺口只報 DP）。22 年、股票 5%、官方平均醫療，同一組隨機數。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, die_with_zero_model as M, num_validation as nv
if __name__ == "__main__":
    p = nv.base(); pol = M.DPPolicy(p, "dp")
    for s in (100, 101):
        r = M.simulate(p, pol, seed=s); q = M.simulate(p, M.RuleOfThumb(p), seed=s)
        for nm, x in (("剩零", r), ("4%法則", q)):
            print(f"seed {s} {nm}: 有缺口 {(x['gap']>0).mean():.1%} | 平均缺口 {x['gap'].mean():.2f} | 耗盡率 {x['exhausted'].mean():.1%} | 平均遺產 {x['bq'].mean():.2f} | 遺產中位 {np.median(x['bq']):.2f}")
