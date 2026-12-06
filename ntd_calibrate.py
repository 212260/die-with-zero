"""Back out preference parameters from observed consumption by age (for education and research only; not investment advice).
Grid-searches (gamma, b, beta, equity return; memory 0.3 and health_mid 70 fixed) so that the model's survivor-mean TOTAL consumption (discretionary + out-of-pocket medical)
matches DGBAS ROC 114 consumption per equivalent adult in each age group (7 groups), with b = 0. Writes run_ntd_calibrate.txt-style output to stdout
and data/ntd_calibration.csv. Income path, essentials floor and medical levels come from the same survey (ntd_common.py).
Caveats: cross-section vs. life cycle; head-of-household age; returns/initial wealth are assumptions; only 7 data points per fit, so parameters are weakly identified.
"""
import itertools, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from multiprocessing import Pool
import ntd_common as nc

OBS = {g: v["cons"] / nc.U for g, v in nc.PROF["groups"].items()}
GRID = list(itertools.product((1.5, 2.0, 3.0), (5.0, 10.0, 20.0, 30.0), (0.98, 1.0), (0.02, 0.03)))   # gamma, b, beta, mu_e (memory 0.3, health_mid 70 fixed; earlier rounds: beta<=0.96 never fits, see run_ntd_calibrate_round*.txt)


def job(x):
    g, b, beta, mu = x
    p = nc.base_params(gamma=g, b=b, memory=0.3, health_mid=70.0, beta=beta, mu_e=mu)
    pol, r = nc.run(p, n=2000, seed=3)
    m = nc.group_means(p, r)
    err = float(np.sqrt(np.mean([(np.log(m[k] / OBS[k])) ** 2 for k in OBS])))
    return x, err, m


if __name__ == "__main__":
    with Pool(min(8, os.cpu_count() or 4)) as pool:
        res = pool.map(job, GRID)
    res.sort(key=lambda t: t[1])
    print(f"U = {nc.U:,.0f} 元；觀察值＝每位成人等值消費；對數誤差 RMSE 越小越貼近")
    print("前 8 名：gamma, b, beta, mu_e -> RMSE")
    for x, e, _ in res[:8]:
        print(f"  {x} -> {e:.3f}")
    x, e, m = res[0]
    print(f"\n最佳 {x}，RMSE={e:.3f}\n{'年齡層':<10}{'觀察(元/年)':>14}{'模型(元/年)':>14}{'觀察(元/月)':>13}{'模型(元/月)':>13}{'差':>8}")
    for g in OBS:
        o, mm = OBS[g] * nc.U, m[g] * nc.U
        print(f"{g:<10}{o:>14,.0f}{mm:>14,.0f}{o/12:>13,.0f}{mm/12:>13,.0f}{mm/o-1:>8.1%}")
    worst = res[-1]
    print(f"\n最差 {worst[0]} RMSE={worst[1]:.3f}（參數對配適有影響，不是任何組合都貼近）")
    import csv, json
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard", "defaults.js"), "w", encoding="utf-8") as f:
        g, bb, beta, mu = res[0][0]
        # note: rerun ntd_identify.py afterwards to re-add the near-best parameter sets
        f.write("// preference defaults = best row of data/ntd_calibration.csv (written by ntd_calibrate.py; do not edit by hand)\nconst DWZ_FIT = " + json.dumps(dict(gamma=g, b=bb, beta=beta, muE=round(mu * 100, 3), memory=0.3, hmid=70.0, rmse=round(res[0][1], 3))) + ";\n")
    with open(os.path.join(nc.npf.D, "ntd_calibration.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["gamma", "b", "beta", "mu_e", "rmse_log"])
        for x, e, _ in res:
            w.writerow([*x, round(e, 4)])
