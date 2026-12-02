"""
Rerun the core checks after adding the LTC disability scenario (exact solve). For education and research only; not investment advice.
Out-of-pocket medical cost is fixed at the official average (sigma=0; see calibrate_medical.py). LTC scenarios:
  No LTC            = the "official average" medical scenario of Sections 9 and 10
  Official out-of-pocket = annual care cost 0.160 (household out-of-pocket: NT$38.8 billion for LTC support services and residential institutions + NT$69.8 billion for home care workers = NT$108.6 billion, divided by the 2024 LTC-needing population of about 892,000,
                 then divided by NT$760,632)
  Full cost of hired caregiver = 0.331 (average regular monthly wage of foreign home caregivers NT$21,000 x 12 / 760,632; wages only, excluding other employer costs, hence low)
  Full cost + halved enjoyment = same as above, with the disabled's enjoyment capacity multiplied by 0.5 (assumption)
Disability onset probability is calibrated to the official "average disability rate at 65+ over the next 10 years of about 16.47%"; the disabled's mortality hazard is multiplied by 2 (assumption); annual growth rate 8% (assumption).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, RuleOfThumb
import die_with_zero_ltc as L
import calibrate_medical as cm
import long_sample as ls

SCEN = ("無長照", "官方自付", "外看全額", "外看全額+享受減半")
SAMPLES = {"22": "短22年(2004-2025)", "54": "長54年(1972-2025)"}
SEEDS = (100, 101)
COST = {"無長照": 0.0, "官方自付": 1086e8 / 892000 / 760632, "外看全額": 21000 * 12 / 760632,
        "外看全額+享受減半": 21000 * 12 / 760632}


def make(scen, sample, level, **kw):
    p = replace(ls.make(SAMPLES[sample], level), **kw)
    m = cm.med_params(p.surv_table)
    p = replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0)
    if scen == "無長照":
        return p
    h0 = L.calibrate_ltc(p)
    return replace(p, ltc_h0=h0, ltc_cost=COST[scen], ltc_qol=0.5 if "減半" in scen else 1.0)


def low_share(r, p):
    Cl = r["C"][p.retire - p.start:]; ok = ~np.isnan(Cl)
    return float((Cl[ok] < 0.5).mean())


def job_A(a):
    scen, sm, lv = a
    p = make(scen, sm, lv); pol = L.LTCPolicy(p); v = []
    for s in SEEDS:
        r = L.simulate_ltc(p, pol, seed=s); q = L.simulate_ltc(p, RuleOfThumb(p), seed=s)
        v.append((r["exhausted"].mean(), q["exhausted"].mean(), r["welfare"].mean() - q["welfare"].mean(),
                  r["ever"].mean(), r["dis_years"].mean(), r["short_years"].sum() / max(r["dis_years"].sum(), 1),
                  low_share(r, p)))
    return ("A", scen, sm, lv, np.mean(v, 0).tolist())


def job_B(a):
    scen, sm, lv, pen = a
    p = make(scen, sm, lv, pension=pen); pol = L.LTCPolicy(p)
    return ("B", scen, sm, (lv, pen), float(np.mean([L.simulate_ltc(p, pol, seed=s)["exhausted"].mean() for s in SEEDS])))


def job_C(a):
    scen, sm, lv, g, hf = a
    p = make(scen, sm, lv, gamma=g, health_floor=hf)
    pol = L.LTCPolicy(p); ap = L.LTCPolicy(p, 0.0); v = []
    for s in SEEDS:
        r0 = L.simulate_ltc(p, pol, seed=s); ra = L.simulate_ltc(p, ap, seed=s)
        v.append((ra["alpha"].mean(), ra["welfare"].mean() - r0["welfare"].mean()))
    return ("C", scen, sm, (lv, g, hf), np.mean(v, 0).tolist())


def main():
    tasks = []
    for sm in SAMPLES:
        for sc in SCEN:
            for (g, hf) in ((1.0, 0.3), (2.0, 0.3), (4.0, 0.3), (2.0, 1.0)):
                tasks.append((job_C, (sc, sm, "0.05", g, hf)))
    for sm in SAMPLES:
        for sc in SCEN:
            for lv in ("0.05", "原始"):
                tasks.append((job_A, (sc, sm, lv)))
                for pen in (0.2, 0.3, 0.4, 0.5):
                    tasks.append((job_B, (sc, sm, lv, pen)))
    res = []
    with ProcessPoolExecutor(max_workers=5) as ex:
        for fu in as_completed([ex.submit(f, a) for f, a in tasks]):
            r = fu.result(); res.append(r); print("done", r[:4], flush=True)
    for sm in SAMPLES:
        print(f"\n===== 樣本 {SAMPLES[sm]} =====")
        print("== A. 剩零 DP vs 傳統 4% 法則（年金替代率 0.30）==")
        for lv in ("0.05", "原始"):
            for sc in SCEN:
                r = [x for x in res if x[0] == "A" and x[1] == sc and x[2] == sm and x[3] == lv][0][4]
                print(f"  股票水準={lv} {sc}: 耗盡率 DP {r[0]:5.1%} | 4%法則 {r[1]:5.1%} | 福利差 {r[2]:+.2f} | 曾失能 {r[3]:4.1%} | "
                      f"平均失能年數 {r[4]:.2f} | 手頭現金不足以付最低生活占失能年數 {r[5]:5.1%} | DP 低消費占比 {r[6]:5.1%}")
        print("== B. 年金替代率對剩零 DP 耗盡率 ==")
        for lv in ("0.05", "原始"):
            for sc in SCEN:
                d = {x[3][1]: x[4] for x in res if x[0] == "B" and x[1] == sc and x[2] == sm and x[3][0] == lv}
                print(f"  股票水準={lv} {sc}: " + "  ".join(f"{k:.1f}→{d[k]:5.1%}" for k in (0.2, 0.3, 0.4, 0.5)))
        print("== C. 65 歲年金化比例（股票 5%，公平價）==")
        for sc in SCEN:
            parts = []
            for k in ((1.0, 0.3), (2.0, 0.3), (4.0, 0.3), (2.0, 1.0)):
                r = [x for x in res if x[0] == "C" and x[1] == sc and x[2] == sm and x[3] == ("0.05",) + k][0][4]
                parts.append(f"γ{k[0]:.0f}/下限{k[1]:.1f}: {r[0]:3.0%}（福利 {r[1]:+.2f}）")
            print(f"  {sc}: " + " | ".join(parts))


if __name__ == "__main__":
    main()
