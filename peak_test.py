"""
Book Rule 8: the optimal net-worth peak is at ages 45-60. Test when the model's net-worth peak occurs, and how sensitive it is to assumptions about the retirement age, annuity replacement rate,
and income growth (working-life income grows with age). Exact solve, 22-year sample, official average medical cost. For education and research only; not investment advice.
Note: income is a fixed value in the model; income growth is approximated by "working-life income x (1+g)^(age-30)", which requires changing income(); the income_g parameter is used here.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
import die_with_zero_model as M
import calibrate_medical as cm
import long_sample as ls

G = {"g": 0.0}


def patched_income(p, a):
    if a < p.retire:
        return p.income * (1.0 + G["g"]) ** (a - p.start)
    return p.pension


def make(level, retire, pension, gamma):
    p = ls.make("短22年(2004-2025)", level)
    m = cm.med_params(p.surv_table)
    return replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0,
                   retire=retire, pension=pension, gamma=gamma)


def job(a):
    level, retire, pension, gamma, g = a
    G["g"] = g
    M.income = patched_income           # overridden within this process only
    import die_with_zero_annuity as A
    A.income = patched_income
    p = make(level, retire, pension, gamma)
    pol = M.DPPolicy(p, "dp")
    r = M.simulate(p, pol, seed=100)
    ages = np.arange(p.start, p.end)
    w = np.nanmedian(r["W"], axis=1); cmed = np.nanmedian(r["C"], axis=1)
    inc = np.array([patched_income(p, x) for x in ages])
    # spending more than earning: the first age (median) at which consumption > this year's income
    over = [int(x) for x, c_, i_ in zip(ages, cmed, inc) if x >= 35 and c_ > i_ + 1e-9]
    return dict(key=a, wpeak=int(ages[np.nanargmax(w)]), wmax=float(np.nanmax(w)), cpeak=int(ages[np.nanargmax(cmed)]),
                first_over=over[0] if over else None, ex=float(r["exhausted"].mean()))


if __name__ == "__main__":
    tasks = []
    for level in ("0.05", "原始"):
        for gamma in (1.0, 4.0):
            for retire in (60, 65, 70):
                for pen in (0.3, 0.5, 0.7):
                    tasks.append((level, retire, pen, gamma, 0.0))
            for g in (0.01, 0.02, 0.03):
                tasks.append((level, 65, 0.3, gamma, g))
    with ProcessPoolExecutor(max_workers=5) as ex:
        res = list(ex.map(job, tasks))
    for r in res:
        level, retire, pen, gamma, g = r["key"]
        print(f"股票 {level:>4} gamma={gamma:.0f} 退休 {retire} 歲 年金 {pen} 收入成長 {g:.0%}: "
              f"財富中位數高峰 {r['wpeak']} 歲 | 消費中位數高峰 {r['cpeak']} 歲 | 消費首次超過收入 {r['first_over']} 歲 | 耗盡率 {r['ex']:.1%}")
