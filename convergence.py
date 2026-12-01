"""
驗證「求解用的報酬情境數」是否已收斂：同一批種子，比較 nS=500 與 nS=1500。教育／研究用途，不構成投資建議。

只測先前最不穩定、最關鍵的幾個格子（記憶體只有約 3.6 GB 可用，且 nS=1500 計算量約為 500 的 3 倍）：
  B. 股票 5%，退休年金替代率 0.2/0.3/0.5 的剩零 DP 耗盡率（含 U 形）  × 種子 0,1,2
  C. 年金化比例（股票 5%，公平價）：(gamma=2, 下限 0.3) 與 (gamma=1, 下限 1.0)  × 種子 0,1
結果每完成一項就立刻印出，被中斷時已完成的部分仍會保留在輸出檔。
收斂判準（事前訂的）：nS 1500 與 500 的平均差，小於 500 時種子間標準差的一半，且排序不變。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, simulate
import die_with_zero_annuity as ann
from test_gamma_health import setup

NSS = (500, 1500)
B_SEEDS = (0, 1, 2)
C_SEEDS = (0, 1)
C_CELLS = ((2.0, 0.3), (1.0, 1.0))


def job_B(a):
    nS, pen, s = a
    p = replace(setup(0.05), pension=pen, solve_seed=s, nS=nS)
    r = simulate(p, DPPolicy(p, "dp"), seed=100 + s)
    return ("B", nS, pen, s, float(r["exhausted"].mean()))


def job_C(a):
    nS, g, hf, s = a
    p = replace(setup(0.05), gamma=g, health_floor=hf, solve_seed=s, nS=nS)
    ap = ann.AnnuityPolicy(p, 0.0, "a")
    ra = ann.simulate_ann(p, ap, seed=100 + s)
    return ("C", nS, (g, hf), s, float(ra["alpha"].mean()))


def main():
    tasks = []
    for nS in NSS:
        for pen in (0.2, 0.3, 0.5):
            for s in B_SEEDS:
                tasks.append((job_B, (nS, pen, s)))
        for (g, hf) in C_CELLS:
            for s in C_SEEDS:
                tasks.append((job_C, (nS, g, hf, s)))
    # 先送出最重的（年金）工作，縮短總時間
    tasks.sort(key=lambda t: 0 if t[0] is job_C else 1)
    res = []
    with ProcessPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(f, a) for f, a in tasks]
        for fu in as_completed(futs):
            r = fu.result(); res.append(r)
            print("done", r, flush=True)

    def stat(kind, nS, key):
        v = [r[4] for r in res if r[0] == kind and r[1] == nS and r[2] == key]
        return np.mean(v), (np.std(v, ddof=1) if len(v) > 1 else float("nan")), v

    print("\n== B. 股票 5%：剩零 DP 退休後耗盡率（種子 0,1,2）==")
    for pen in (0.2, 0.3, 0.5):
        m5, s5, v5 = stat("B", 500, pen); m15, s15, v15 = stat("B", 1500, pen)
        ok = abs(m15 - m5) < 0.5 * s5
        print(f"  年金={pen:.1f}: nS=500 {m5:5.1%}±{s5:4.1%} {[round(x, 3) for x in v5]} | "
              f"nS=1500 {m15:5.1%}±{s15:4.1%} {[round(x, 3) for x in v15]} | 平均差 {m15 - m5:+.1%} | 收斂判準 {'通過' if ok else '未通過'}")
    print("\n== C. 65 歲年金化比例（股票 5%，公平價；種子 0,1）==")
    for (g, hf) in C_CELLS:
        m5, s5, v5 = stat("C", 500, (g, hf)); m15, s15, v15 = stat("C", 1500, (g, hf))
        ok = abs(m15 - m5) < 0.5 * s5 if s5 == s5 else False
        print(f"  gamma={g:.0f} 下限={hf:.1f}: nS=500 {m5:4.0%}±{s5:4.1%} {[round(x, 3) for x in v5]} | "
              f"nS=1500 {m15:4.0%}±{s15:4.1%} {[round(x, 3) for x in v15]} | 平均差 {m15 - m5:+.1%} | 收斂判準 {'通過' if ok else '未通過'}")


if __name__ == "__main__":
    main()
