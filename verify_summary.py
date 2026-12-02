"""Uses exact solves to check the numbers in the summary and conclusion tables."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, simulate
import die_with_zero_annuity as ann
import calibrate_real as cr
from test_gamma_health import setup

def path(a):
    tag, target, g = a
    p = replace(setup(target), gamma=g, exact_hist=True)
    r = simulate(p, DPPolicy(p, "dp"), seed=100)
    med = np.nanmedian(r["C"], axis=1); ages = np.arange(p.start, p.end)
    return ("path", tag, g, med[45-p.start], med[85-p.start], int(ages[med.argmax()]), float(med.max()),
            float(np.nanmedian(r["bq"])))

def load(a):
    g, load = a
    p = replace(setup(0.05), gamma=g, exact_hist=True)
    ap = ann.AnnuityPolicy(p, load, "a"); ra = ann.simulate_ann(p, ap, seed=100)
    return ("load", g, load, float(ra["alpha"].mean()))

if __name__ == "__main__":
    eqm = float(np.mean([x[1] for x in cr.build_returns()]))
    with ProcessPoolExecutor(max_workers=5) as ex:
        fs = [ex.submit(path, (t, v, g)) for t, v in (("5%", 0.05), ("12.77%", eqm)) for g in (1.0, 4.0)]
        fs += [ex.submit(load, (g, l)) for g in (1.0, 2.0, 4.0) for l in (0.0, 0.15, 0.30)]
        for f in fs:
            r = f.result()
            if r[0] == "path":
                print(f"股票 {r[1]} gamma={r[2]:.0f}: 45歲中位消費 {r[3]:.2f}  85歲 {r[4]:.2f}  高峰年齡 {r[5]}  高峰值 {r[6]:.2f}  遺產中位數 {r[7]:.2f}")
            else:
                print(f"gamma={r[1]:.0f} 年金加價 {r[2]:.0%}: 年金化比例 {r[3]:.0%}")
