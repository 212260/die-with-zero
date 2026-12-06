"""Solver-noise check for the Python reference (for education and research only; not investment advice).
Baseline calibrated parameters; number of return scenarios nS in 40..1200 and 3 solve seeds; reports survivor medians at age 65 (NT$) and the exhaustion rate.
Shows how much of any JS-vs-Python gap is just scenario-sampling noise. Takes a few minutes (multiprocessing).
"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from multiprocessing import Pool
import ntd_common as nc
CAL = dict(gamma=1.5, b=30.0, beta=0.99, mu_e=0.02, memory=0.3, health_mid=70.0, nW=110, nC=80, c_pow=3.0, moment_match=True)

def job(x):
    nS, seed = x
    p = nc.base_params(**CAL, nS=nS, solve_seed=seed)
    pol, r = nc.run(p, n=4000, seed=1)
    T = nc.total_cons(p, r)
    return nS, seed, float(np.nanmedian(T[40])) * nc.U / 12, float(np.nanmedian(r["W"][40])) * nc.U / 1e4, float(np.nanmedian(r["W"][20])) * nc.U / 1e4

if __name__ == "__main__":
    with Pool(min(8, os.cpu_count() or 4)) as pool:
        res = pool.map(job, list(itertools.product((40, 80, 160, 320, 600, 1200), (0, 1, 2))))
    print("nS   seed  月消費65歲(元)  資產65歲(萬)  資產45歲(萬)")
    for r in res:
        print(f"{r[0]:<5}{r[1]:<6}{r[2]:>12,.0f}{r[3]:>14,.0f}{r[4]:>14,.0f}")
    for nS in (40, 80, 160, 320, 600, 1200):
        v = np.array([r[2:] for r in res if r[0] == nS])
        print(f"nS={nS:<5} 三個種子的平均／最大最小差：月消費 {v[:,0].mean():,.0f}／{np.ptp(v[:,0]):,.0f}；65歲資產 {v[:,1].mean():,.0f}／{np.ptp(v[:,1]):,.0f}；45歲資產 {v[:,2].mean():,.0f}／{np.ptp(v[:,2]):,.0f}")
