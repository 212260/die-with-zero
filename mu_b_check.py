"""The code reviewer pointed out: the annuity pricing discount rate uses the Params.mu_b default of 1%, inconsistent with historical bond returns. Follow-up test: how much the annuitization share changes after mu_b is set to the sample bond mean. 22-year sample, equity 5%, no medical cost, floor 0.3."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np, die_with_zero_annuity as ann, long_sample as ls
def job(a):
    sm, g, tag = a
    p = ls.make(sm, "0.05"); mb = float(p.hist[:, 1].mean() - 1)
    p = replace(p, gamma=g, mu_b=(mb if tag == "樣本" else 0.010))
    ap = ann.AnnuityPolicy(p, 0.0, "a"); r = ann.simulate_ann(p, ap, seed=100)
    return a, mb, float(r["alpha"].mean())
if __name__ == "__main__":
    tasks = [(sm, g, tag) for sm in ("短22年(2004-2025)", "長54年(1972-2025)") for g in (1.0, 2.0, 4.0) for tag in ("預設1%", "樣本")]
    with ProcessPoolExecutor(max_workers=1) as ex:
        for a, mb, al in ex.map(job, tasks):
            print(f"{a[0]} gamma={a[1]:.0f} 折現率={'1.00%' if a[2]=='預設1%' else f'{mb:.2%}(樣本債券平均)'}: 年金化 {al:.0%}")
