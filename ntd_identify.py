"""Identification check for the preference fit (for education and research only; not investment advice).
Extends the ntd_calibrate grid beyond its earlier edges (b up to 100, gamma down to 1.0) to see whether the RMSE minimum is interior,
and lists every combination within 0.02 of the best (the 'near-best set' used for the dashboard's parameter-range display).
Writes data/ntd_identify.csv. Takes ~6 minutes (multiprocessing).
"""
import itertools, os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from multiprocessing import Pool
import ntd_common as nc
from ntd_calibrate import job

def write_near(rows, best):
    """add the near-best parameter sets (RMSE <= best+0.02) to dashboard/defaults.js so the dashboard can show a parameter-uncertainty range"""
    import json, re
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard", "defaults.js")
    txt = open(p, encoding="utf-8").read()
    fit = json.loads(txt[txt.index("{"):txt.rindex("}") + 1])
    fit["near"] = [dict(gamma=r[0], b=r[1], beta=r[2], muE=round(r[3] * 100, 3), rmse=round(r[4], 3)) for r in rows if r[4] <= best + 0.02]
    fit["near_note"] = "near-best set from ntd_identify.py (nS=60 solves, so differences of ~0.01 in RMSE are within noise)"
    head = txt[:txt.index("const")]
    open(p, "w", encoding="utf-8").write(head + "const DWZ_FIT = " + json.dumps(fit) + ";\n")


GRID = list(itertools.product((1.0, 1.5, 2.0), (20.0, 30.0, 50.0, 100.0), (0.98, 0.99), (0.01, 0.02, 0.03)))   # gamma, b, beta, mu_e

if __name__ == "__main__":
    with Pool(min(8, os.cpu_count() or 4)) as pool:
        res = pool.map(job, GRID)
    res.sort(key=lambda t: t[1])
    best = res[0][1]
    print(f"網格 {len(GRID)} 組；最佳 RMSE={best:.3f}")
    print("前 12 名：gamma, b, beta, mu_e -> RMSE")
    for x, e, _ in res[:12]:
        print(f"  {x} -> {e:.3f}")
    for name, i, vals in (("gamma", 0, (1.0, 1.5, 2.0)), ("b", 1, (20.0, 30.0, 50.0, 100.0)), ("beta", 2, (0.98, 0.99)), ("mu_e", 3, (0.01, 0.02, 0.03))):
        print(f"剖面（固定 {name}，其餘取最小）：" + "  ".join(f"{v}:{min(e for x, e, _ in res if x[i] == v):.3f}" for v in vals))
    near = [(x, e) for x, e, _ in res if e <= best + 0.02]
    print(f"近似最佳（RMSE ≤ 最佳+0.02）共 {len(near)} 組：")
    for x, e in near:
        print(f"  {x} -> {e:.3f}")
    with open(os.path.join(nc.npf.D, "ntd_identify.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["gamma", "b", "beta", "mu_e", "rmse_log"])
        for x, e, _ in res:
            w.writerow([*x, round(e, 4)])
    write_near([(*x, e) for x, e, _ in res], best)
