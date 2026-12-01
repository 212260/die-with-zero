"""
用主計總處家庭收支調查（114 年，依戶長年齡）的「每人醫療保健支出」重新校準醫療自付，作為第 3.7 節的穩健性檢查。
家庭收支調查的醫療保健口徑較廣（含門診、住院自付、藥品、保健用品等），每人：未滿 65 歲各組約 4.0–4.9 萬，65 歲以上 7.0 萬。
與衛福部 NHE 家庭自付（每人約 3.0 萬）相比：工作年齡較高、年齡梯度較平坦（65+ 約為全體每人的 1.45 倍，而非 2.54 倍）。
做法：med_work = 30–64 歲每人平均 / 760,632；65 歲以上的存活者加權平均 = 70,074 元（成長率仍假設 3%）。
比較 NHE 校準（原先）與調查校準：剩零 vs 4% 法則、年金化比例。精確求解，22 年樣本。教育／研究用途，不構成投資建議。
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
# 114 年家庭收支調查：各組每人醫療保健（元）與人口（戶數×每戶人數）
HH = np.array([351508, 513233, 737901, 1001386, 2226900, 2243739], float)
PPL = np.array([2.74, 3.06, 3.18, 3.30, 3.21, 2.60])
MED_PC = np.array([109457, 130108, 131240, 130491, 128809, 128094]) / PPL    # 未滿30…55–64 每人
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
