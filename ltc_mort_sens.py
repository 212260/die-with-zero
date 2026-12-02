"""
LTC disability: sensitivity to the multiplier on the disabled's mortality hazard (1, 2, 3) (exact solve). For education and research only; not investment advice.
Each multiplier recalibrates the disability onset probability so that the average disability rate at 65+ is still the official 16.47% (the higher the multiplier, the shorter the disabled live, and the higher the onset probability needed to keep the same disability rate).
Out-of-pocket medical cost is the official average (sigma=0). Scenarios: official out-of-pocket (0.160), full cost of hired caregiver (0.331). Samples: 22 years, 54 years.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from dataclasses import replace
from die_with_zero_model import RuleOfThumb
import die_with_zero_ltc as L
import calibrate_medical as cm
import long_sample as ls
from ltc_rerun import SAMPLES, COST

MORTS = (1.0, 2.0, 3.0)
SCEN = ("官方自付", "外看全額")
SEEDS = (100, 101)


def make(scen, sample, level, mort, **kw):
    p = replace(ls.make(SAMPLES[sample], level), **kw)
    m = cm.med_params(p.surv_table)
    p = replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], med_sigma=0.0, ltc_mort=mort)
    h0 = L.calibrate_ltc(p)
    return replace(p, ltc_h0=h0, ltc_cost=COST[scen])


def job_A(a):
    scen, sm, lv, mort = a
    p = make(scen, sm, lv, mort); pol = L.LTCPolicy(p); v = []
    for s in SEEDS:
        r = L.simulate_ltc(p, pol, seed=s); q = L.simulate_ltc(p, RuleOfThumb(p), seed=s)
        v.append((r["exhausted"].mean(), q["exhausted"].mean(), r["welfare"].mean() - q["welfare"].mean(),
                  r["ever"].mean(), r["dis_years"].mean(), r["short_years"].sum() / max(r["dis_years"].sum(), 1)))
    return ("A", scen, sm, lv, mort, np.mean(v, 0).tolist(), p.ltc_h0)


def job_C(a):
    scen, sm, mort, g, hf = a
    p = make(scen, sm, "0.05", mort, gamma=g, health_floor=hf)
    pol = L.LTCPolicy(p); ap = L.LTCPolicy(p, 0.0); v = []
    for s in SEEDS:
        r0 = L.simulate_ltc(p, pol, seed=s); ra = L.simulate_ltc(p, ap, seed=s)
        v.append((ra["alpha"].mean(), ra["welfare"].mean() - r0["welfare"].mean()))
    return ("C", scen, sm, mort, (g, hf), np.mean(v, 0).tolist())


def main():
    tasks = []
    for sm in SAMPLES:
        for sc in SCEN:
            for mo in MORTS:
                for (g, hf) in ((2.0, 0.3), (4.0, 0.3), (2.0, 1.0)):
                    tasks.append((job_C, (sc, sm, mo, g, hf)))
    for sm in SAMPLES:
        for sc in SCEN:
            for mo in MORTS:
                for lv in ("0.05", "原始"):
                    tasks.append((job_A, (sc, sm, lv, mo)))
    res = []
    with ProcessPoolExecutor(max_workers=5) as ex:
        for fu in as_completed([ex.submit(f, a) for f, a in tasks]):
            r = fu.result(); res.append(r); print("done", r[:5], flush=True)
    for sm in SAMPLES:
        print(f"\n===== 樣本 {SAMPLES[sm]} =====")
        print("== A. 剩零 DP vs 4% 法則（年金替代率 0.30）==")
        for lv in ("0.05", "原始"):
            for sc in SCEN:
                for mo in MORTS:
                    x = [y for y in res if y[0] == "A" and y[1] == sc and y[2] == sm and y[3] == lv and y[4] == mo][0]
                    r = x[5]
                    print(f"  股票水準={lv} {sc} 死亡倍數={mo:.0f}（h0={x[6]:.4f}）: 耗盡率 DP {r[0]:5.1%} | 4%法則 {r[1]:5.1%} | "
                          f"福利差 {r[2]:+.2f} | 曾失能 {r[3]:4.1%} | 平均失能年數 {r[4]:.2f} | 現金不足以付最低生活占失能年數 {r[5]:5.1%}")
        print("== C. 65 歲年金化比例（股票 5%，公平價）==")
        for sc in SCEN:
            for mo in MORTS:
                parts = []
                for k in ((2.0, 0.3), (4.0, 0.3), (2.0, 1.0)):
                    r = [y for y in res if y[0] == "C" and y[1] == sc and y[2] == sm and y[3] == mo and y[4] == k][0][5]
                    parts.append(f"γ{k[0]:.0f}/下限{k[1]:.1f}: {r[0]:3.0%}（福利 {r[1]:+.2f}）")
                print(f"  {sc} 死亡倍數={mo:.0f}: " + " | ".join(parts))


if __name__ == "__main__":
    main()
