"""Numerical validation D and E: solve/simulate consistency (Gauss-Hermite 5, 7, 9 points; simulate continuous or discrete) and regression check."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import num_validation as nv
import die_with_zero_model as M
import long_sample as ls

if __name__ == "__main__":
    cs = [(5, False), (5, True), (7, False), (7, True), (9, False), (9, True)]
    with ProcessPoolExecutor(max_workers=3) as ex:
        rr = list(ex.map(nv.job_cons, cs))
    b0 = rr[0][1]
    print("== D. 求解／模擬一致性（sigma=1 醫療衝擊，3 組模擬種子）==")
    for a, v in rr:
        print(f"  GH {a[0]} 點、模擬{'離散' if a[1] else '連續'}: 耗盡率 {v[0]:.2%}（對 GH5 連續 {(v[0]-b0[0])*100:+.2f}pp） | 福利 {v[1]:.3f}")
    print("== E. 回歸檢查 ==")
    p = nv.base(); r = M.simulate(p, M.DPPolicy(p, "dp"), seed=100)
    print(f"  官方平均醫療：耗盡率 {r['exhausted'].mean():.2%}（舊 61.97%）")
    p0 = ls.make("短22年(2004-2025)", "0.05"); r0 = M.simulate(p0, M.DPPolicy(p0, "dp"), seed=100)
    print(f"  無醫療：耗盡率 {r0['exhausted'].mean():.2%}（舊約 51.4%）")
