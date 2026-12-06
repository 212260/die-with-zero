"""Shared helpers for the NT$ version of the model (for education and research only; not investment advice).
Unit U = mean non-asset income of ages 30-64 per equivalent adult (NT$/year, DGBAS ROC 114). All Params amounts are multiples of U; multiply by U to get NT$.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dataclasses import replace
import ntd_profile as npf
from die_with_zero_model import Params, DPPolicy, simulate, enjoyment

PROF = npf.build()
U = PROF["income_mean"]
AGES = npf.AGES
START, END = 25, 100
QX = npf.mortality()["total"]                      # ages 25..99


def med_levels(k=0.03, retire=65):
    """medical spending in units of U: working-age level and the age-65 level whose survivor-weighted 65+ average equals the survey value"""
    med = PROF["medical"]
    work = float(med[(AGES >= START) & (AGES < retire)].mean()) / U
    ages = np.arange(retire, END)
    lx = np.ones(len(ages))
    for i in range(1, len(ages)):
        lx[i] = lx[i - 1] * (1 - QX[ages[i - 1] - START])
    shape = np.exp(k * (ages - retire))
    avg65 = float(med[-1]) / U
    return work, avg65 / float((lx * shape).sum() / lx.sum()), k


def base_params(**kw):
    work, m65, k = med_levels(kw.pop("med_k", 0.03), kw.get("retire", 65))
    p = Params(start=START, end=END, retire=65, w0=0.3, cmin=PROF["cmin_q1"] / U, mu_e=0.04, sd_e=0.17, mu_b=0.01, sd_b=0.05,
               surv_table={a: QX[a - START] for a in range(START, END)}, med_scale=m65, med_work=work, med_k=k, med_sigma=0.5,
               nW=100, nC=80, c_pow=3.0, moment_match=True, nS=60, e_grid=(0.0, 0.25, 0.5, 0.75, 1.0), wmax=60.0)
    p = replace(p, inc_path=np.array(PROF["income_shape"]))
    return replace(p, **kw)


def run(p, n=4000, seed=1):
    pol = DPPolicy(p, "x")
    r = simulate(p, pol, n=n, seed=seed)
    return pol, r


def total_cons(p, r):
    """discretionary + out-of-pocket medical consumption per age, shape [ages, n] (units of U)"""
    from die_with_zero_model import med_mean
    m = np.array([med_mean(p, a) for a in range(p.start, p.end)])[:, None]
    return r["C"] + m


def group_means(p, r):
    """survivor-mean total consumption per DGBAS age group (units of U)"""
    T = np.nanmean(total_cons(p, r), axis=1)
    out = {}
    bounds = {"未滿30歲": (25, 29), "30-34歲": (30, 34), "35-39歲": (35, 39), "40-44歲": (40, 44), "45-54歲": (45, 54), "55-64歲": (55, 64)}
    for g, (lo, hi) in bounds.items():
        out[g] = float(T[lo - p.start:hi - p.start + 1].mean())
    alive = np.array([np.mean(~np.isnan(r["C"][a - p.start])) for a in range(65, p.end)])
    out["65歲及以上"] = float((T[65 - p.start:] * alive).sum() / alive.sum())
    return out
