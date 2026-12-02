"""Where the bottom of the depletion rate versus annuity replacement rate curve moves once out-of-pocket medical cost is added (exact solve, equity 5%, 22-year sample, official average out-of-pocket)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import med_rerun as m
from die_with_zero_model import DPPolicy, simulate

def job(a):
    sc, pen = a
    p = m.make(sc, 0.05, pension=pen); r = simulate(p, DPPolicy(p, "dp"), seed=100)
    return sc, pen, float(r["exhausted"].mean())

if __name__ == "__main__":
    t = [("官方平均", x) for x in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0)]
    with ProcessPoolExecutor(5) as ex:
        res = list(ex.map(job, t))
    print("官方平均（σ=0）股票 5%：" + "  ".join(f"{p:.1f}→{e:.1%}" for _, p, e in res))
