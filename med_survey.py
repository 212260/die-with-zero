"""
Recalibrate out-of-pocket medical cost with DGBAS Household Income and Expenditure Survey (ROC year 114, by household head's age) "per-person health-care spending", as a robustness check for Section 3.7.
The survey's health-care definition is broader (outpatient, inpatient out-of-pocket, drugs, health supplies, etc.); per person: about NT$40,000-49,000 for each group under 65, NT$70,000 for 65+.
Compared with the MOHW NHE household out-of-pocket (about NT$30,000 per person): higher at working ages and a flatter age gradient (65+ is about 1.45 times the all-ages per-person figure, not 2.54).
Method: med_work = per-person average at ages 30-64 / 760,632; survivor-weighted average at 65+ = NT$70,074 (growth rate still assumed to be 3%).
Compare the NHE calibration (original) with the survey calibration: die-with-zero vs the 4% rule, annuitization share. Exact solve, 22-year sample. For education and research only; not investment advice.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, RuleOfThumb, simulate
import die_with_zero_annuity as ann
import calibrate_medical as cm
import long_sample as ls

SALARY = cm.SALARY
# ROC year 114 Household Income and Expenditure Survey: per-person health-care spending (NT$) and population (households x persons per household) by group
HH = np.array([351508, 513233, 737901, 1001386, 2226900, 2243739], float)
PPL = np.array([2.74, 3.06, 3.18, 3.30, 3.21, 2.60])
MED_PC = np.array([109457, 130108, 131240, 130491, 128809, 128094]) / PPL    # per person, groups from under 30 to 55-64
POP = HH * PPL
WORK_AVG = float((MED_PC * POP).sum() / POP.sum())
OLD_AVG = 133140 / 1.90


def survey_params(q, k=0.03, retire=65, end=100):
    ages = np.arange(retire, end)
    lx = np.ones(len(ages))
    for i in range(1, len(ages)):
        lx[i] = lx[i - 1] * (1 - min(max(q[ages[i - 1]], 0.0), 1.0))
    shape = np.exp(k * (ages - retire))
    m0 = OLD_AVG / SALARY / float((lx * shape).sum() / lx.sum())
    return dict(med_scale=m0, med_work=WORK_AVG / SALARY, med_k=k)


def make(calib, level, **kw):
    p = replace(ls.make("短22年(2004-2025)", level), **kw)
    m = cm.med_params(p.surv_table) if calib == "NHE" else survey_params(p.surv_table)
    return replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0)


def job_A(a):
    calib, level = a
    p = make(calib, level); pol = DPPolicy(p, "dp"); v = []
    for s in (100, 101):
        r = simulate(p, pol, seed=s); q = simulate(p, RuleOfThumb(p), seed=s)
        v.append((r["exhausted"].mean(), q["exhausted"].mean(), r["welfare"].mean() - q["welfare"].mean()))
    return ("A", calib, level, np.mean(v, 0).tolist())


def job_C(a):
    calib, g = a
    p = make(calib, "0.05", gamma=g)
    pol = DPPolicy(p, "dp"); ap = ann.AnnuityPolicy(p, 0.0, "a"); v = []
    for s in (100, 101):
        r0 = simulate(p, pol, seed=s); ra = ann.simulate_ann(p, ap, seed=s)
        v.append(ra["alpha"].mean())
    return ("C", calib, g, float(np.mean(v)))


if __name__ == "__main__":
    import calibrate_real as cr
    from die_with_zero_model import Params
    q, _, _ = cr.build_mortality(Params())
    m1, m2 = cm.med_params(q), survey_params(q)
    print(f"NHE 校準：工作期 {m1['med_work']:.4f}（{m1['med_work']*SALARY:,.0f} 元）、65 歲 {m1['med_scale']:.4f}（{m1['med_scale']*SALARY:,.0f} 元）")
    print(f"調查校準：工作期 {m2['med_work']:.4f}（{m2['med_work']*SALARY:,.0f} 元）、65 歲 {m2['med_scale']:.4f}（{m2['med_scale']*SALARY:,.0f} 元）；"
          f"未滿 65 歲每人加權平均 {WORK_AVG:,.0f} 元、65+ 每人 {OLD_AVG:,.0f} 元")
    tasks = [(job_A, (c, l)) for c in ("NHE", "調查") for l in ("0.05", "原始")] + [(job_C, (c, g)) for c in ("NHE", "調查") for g in (1.0, 2.0, 4.0)]
    with ProcessPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(f, a) for f, a in tasks]
        res = [f.result() for f in futs]
    for r in res:
        if r[0] == "A":
            print(f"醫療校準={r[1]} 股票 {r[2]}: 剩零耗盡率 {r[3][0]:.1%} | 4% 法則 {r[3][1]:.1%} | 福利差 {r[3][2]:+.2f}")
    for r in res:
        if r[0] == "C":
            print(f"醫療校準={r[1]} gamma={r[2]:.0f}: 年金化比例 {r[3]:.0%}")
