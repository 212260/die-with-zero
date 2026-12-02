"""
Cross-country long-run returns (Jorda-Schularick-Taylor R6, data/jst/JSTdatasetR6.dta). For education and research only; not investment advice.
Real return = (1 + nominal total return)/(1 + inflation) - 1, inflation from the annual change in cpi; equities use eq_tr, bonds use bond_tr (total return, including price changes).
Samples: US, UK, Japan, Germany (from 1950 to avoid hyperinflation), pooled 17 countries 1950-2020 (300 country-years drawn at random), pooled 17 countries 1900-2020 (300 country-years drawn at random).
Solve: exact (all sample years equally weighted, iid); welfare and depletion-rate comparison as in long_sample. Levels: raw, shifted to 5%.
Note: the model assumes iid returns, so this only changes the return distribution and does not handle serial correlation (a block bootstrap would need separate treatment; see the report's limitations).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from dataclasses import replace
import die_with_zero_model as M
import die_with_zero_annuity as ann
import calibrate_real as cr

HERE = os.path.dirname(os.path.abspath(__file__))


def load():
    d = pd.read_stata(os.path.join(HERE, "data", "jst", "JSTdatasetR6.dta"))
    d = d.sort_values(["country", "year"])
    d["infl"] = d.groupby("country").cpi.pct_change(fill_method=None)
    d["re"] = (1 + d.eq_tr) / (1 + d.infl) - 1
    d["rb"] = (1 + d.bond_tr) / (1 + d.infl) - 1
    return d.dropna(subset=["re", "rb"])


def sample(d, name):
    if name in ("USA", "UK", "Japan"):
        s = d[(d.country == name) & (d.year >= 1900)]
    elif name == "Germany":
        s = d[(d.country == "Germany") & (d.year >= 1950)]
    elif name == "17國1950-2020":
        s = d[(d.year >= 1950) & (d.year <= 2020)].sample(300, random_state=1)
    else:
        s = d[(d.year >= 1900) & (d.year <= 2020)]
        s = s.sample(300, random_state=1)
    return np.column_stack([s.re.values, s.rb.values])


def make(arr, level):
    eq = arr[:, 0].copy()
    if level != "原始":
        eq = eq - (eq.mean() - float(level))
    base = M.Params()
    q, _, _ = cr.build_mortality(base)
    return replace(base, surv_table=q, hist=np.column_stack([1 + eq, 1 + arr[:, 1]]), pension=0.30, exact_hist=True)


def job(a):
    name, level = a
    arr = sample(load(), name)
    p = make(arr, level)
    pol = M.DPPolicy(p, "dp"); v = []
    for s in (100, 101):
        r = M.simulate(p, pol, seed=s); q = M.simulate(p, M.RuleOfThumb(p), seed=s)
        v.append((r["exhausted"].mean(), q["exhausted"].mean(), r["welfare"].mean() - q["welfare"].mean()))
    pg = replace(p, gamma=2.0); ap = ann.AnnuityPolicy(pg, 0.0, "a"); ra = ann.simulate_ann(pg, ap, seed=100)
    st = (len(arr), float(arr[:, 0].mean()), float(np.exp(np.log1p(arr[:, 0]).mean()) - 1), float(arr[:, 0].std()), float(arr[:, 1].mean()))
    return a, np.mean(v, 0).tolist(), float(ra["alpha"].mean()), st


if __name__ == "__main__":
    names = ["USA", "UK", "Japan", "Germany", "17國1950-2020", "17國1900-2020"]
    tasks = [(n, lv) for n in names for lv in ("原始", "0.05")]
    from concurrent.futures import as_completed
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(job, t) for t in tasks]
        res = []
        for f in as_completed(futs):
            res.append(f.result()); a, v, al, st = res[-1]
            print(f"{a[0]:<14} 水準 {a[1]:<4} | n={st[0]:>4} 股票實質算術 {st[1]:.1%} 幾何 {st[2]:.1%} sd {st[3]:.1%} 債券 {st[4]:.1%} | "
                  f"剩零耗盡率 {v[0]:.1%} 4%法則 {v[1]:.1%} 福利差 {v[2]:+.2f} | gamma=2 年金化 {al:.0%}", flush=True)
