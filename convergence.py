"""
Checks whether the number of return scenarios used in solving has converged: same seeds, compare nS=500 and nS=1500. For education and research only; not investment advice.

Only the cells that were least stable and most critical before are tested (only about 3.6 GB of memory is available, and nS=1500 costs about 3 times nS=500):
  B. Equity 5%, retirement annuity replacement rate 0.2/0.3/0.5: die-with-zero DP depletion rate (including the U shape) x seeds 0,1,2
  C. Annuitization share (equity 5%, fair price): (gamma=2, floor 0.3) and (gamma=1, floor 1.0) x seeds 0,1
Each result is printed as soon as it finishes, so the completed part is kept in the output file if the run is interrupted.
Convergence criterion (set beforehand): the mean difference between nS 1500 and 500 is smaller than half the between-seed standard deviation at 500, and the ordering is unchanged.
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
    # submit the heaviest (annuity) jobs first to shorten the total time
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
