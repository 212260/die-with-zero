"""NT$ scenario table from the Python reference model (for education and research only; not investment advice).
Baseline = calibrated parameters from ntd_calibrate.py (gamma 1.5, b 30, beta 0.98, equity return 2%), income/medical/floor from the DGBAS ROC 114 survey.
Each row changes one or a few variables; outputs are survivor medians in NT$ (real). Writes data/ntd_scenarios.csv. Takes a few minutes (multiprocessing).
"""
import os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dataclasses import replace
from multiprocessing import Pool
import ntd_common as nc

U = nc.U
CAL = dict(gamma=1.5, b=30.0, beta=0.99, mu_e=0.02, memory=0.3, health_mid=70.0, nW=110, nC=80, c_pow=3.0, moment_match=True, nS=300)
Q = nc.PROF["quintile"]; QK = list(Q)
NA = nc.U / float(np.mean(nc.PROF["disp_income"][(nc.AGES >= 30) & (nc.AGES <= 64)]))


def quint(i):
    inc = Q[QK[i]]["disp"] * NA
    return inc


def scen():
    ret_ratio = nc.PROF["ret_income"] / U
    out = [("基準（全國平均，校準參數）", {})]
    for i, nm in ((0, "所得最低 20%"), (2, "所得中間 20%"), (4, "所得最高 20%")):
        out.append((nm, dict(_income=quint(i))))
    out += [
        ("死時剩零 b=0", dict(b=0.0)),
        ("退休 55 歲", dict(retire=55)), ("退休 70 歲", dict(retire=70)),
        ("只領勞保年金（退休收入 231,744）", dict(_ret=231744)),
        ("很怕風險 gamma=3", dict(gamma=3.0)),
        ("股票報酬 4%", dict(mu_e=0.04)), ("股票報酬 0.5%、債券 0", dict(mu_e=0.005, mu_b=0.0)),
        ("醫療 x2.5", dict(_med=2.5)),
        ("多活 5 年", dict(_shift=5.0)),
        ("名目年金（通膨 2%）", dict(pension_infl=0.02)),
        ("稅：工作 10%、退休 5%、利得 15%", dict(tax_work=0.10, tax_pension=0.05, tax_gain=0.15)),
        ("死時剩零 + 只領勞保年金", dict(b=0.0, _ret=231744)),
    ]
    return out


def job(item):
    name, o = item
    o = dict(o)
    inc = o.pop("_income", None); ret = o.pop("_ret", None); med = o.pop("_med", 1.0); shift = o.pop("_shift", 0.0)
    unit = inc if inc else U
    p = nc.base_params(**{**CAL, **o})
    path = np.array(nc.PROF["income_shape"]) * (unit / U)
    if ret is not None:
        path = path.copy(); path[p.retire - p.start:] = ret / U
    elif inc:
        path = path.copy()
    p = replace(p, inc_path=path, med_scale=p.med_scale * med, med_work=p.med_work * med, w0=0.3 * unit / U)
    pol = nc.DPPolicy(p, "x")
    from die_with_zero_model import simulate
    r = simulate(p, pol, n=4000, seed=1, shift=shift)
    T = nc.total_cons(p, r)
    a0 = p.start
    md = lambda M, a: float(np.nanmedian(M[a - a0])) * U
    W = r["W"]
    wi = np.nanmedian(W, axis=1); peak = int(np.argmax(wi)) + a0
    return dict(情境=name, 退休時資產萬=md(W, p.retire) / 1e4, 高峰年齡=peak, 月消費45=md(T, 45) / 12, 月消費65=md(T, 65) / 12, 月消費80=md(T, 80) / 12,
                退休後見底率=float(r["exhausted"].mean()), 遺產中位萬=float(np.median(r["bq"])) * U / 1e4,
                終身消費萬=float(np.nansum(T, axis=0).mean()) * U / 1e4, 安全網年數=float(r["gap_years"].mean()))


if __name__ == "__main__":
    S = scen()
    with Pool(min(8, os.cpu_count() or 4)) as pool:
        rows = pool.map(job, S)
    keys = list(rows[0])
    with open(os.path.join(nc.npf.D, "ntd_scenarios.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, keys); w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print(f"U = {U:,.0f}；單位：新台幣（實質）；存活者中位數")
    print(f"{'情境':<30}{'退休資產萬':>10}{'高峰歲':>7}{'月消費45':>9}{'月消費65':>9}{'月消費80':>9}{'見底率':>8}{'遺產萬':>8}{'終身消費萬':>10}")
    for r in rows:
        print(f"{r['情境']:<28}{r['退休時資產萬']:>10,.0f}{r['高峰年齡']:>7}{r['月消費45']:>9,.0f}{r['月消費65']:>9,.0f}{r['月消費80']:>9,.0f}{r['退休後見底率']:>8.1%}{r['遺產中位萬']:>8,.0f}{r['終身消費萬']:>10,.0f}")
