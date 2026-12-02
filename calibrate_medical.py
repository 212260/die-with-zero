"""
Calibration of out-of-pocket medical spending (for education and research only; not investment advice). Official sources:
  Ministry of Health and Welfare, "National Health Expenditure, ROC Year 113" (2026-02):
    National health expenditure NHE NT$1,889.7 billion, NT$80,719 per person -> mid-year population ~ 1,889.7 billion / 80,719 = 23.41 million;
    household sector (out-of-pocket, excluding NHI premiums) NT$703.6 billion, 37.2% of NHE.
  DGBAS National Statistics Bulletin No. 231 (ROC year 109 data):
    Age 65+ is 15.7% of the population and 39.8% of NHI medical expenditure; 0-14 12.6% / 5.4%; 15-64 71.7% / 54.8% (45-64 is 30.0%, 15-44 is 41.7%).
    -> Use NHI usage shares as age-relative factors: 65+ is 39.8/15.7 = 2.54 times the average, 15-64 is 54.8/71.7 = 0.76 times.
  Salary unit: same as before; model 1.0 = ROC year 114 per-capita annual total salary NT$760,632 (as reported by the media).
Assumptions (parts the official data do not cover):
  1. The age distribution of out-of-pocket spending is assumed proportional to the age distribution of NHI usage (out-of-pocket includes self-paid drugs, supplies and devices, which may not hold).
  2. Out-of-pocket spending grows k = 3% a year after 65 (the official data only give the 65+ total, not by age).
  3. Dispersion sigma of single-year out-of-pocket spending: the official data only give the mean, not the distribution; it is an assumption.
  4. Whether out-of-pocket long-term-care spending (NT$38.8 billion for LTC support services and residential institutions, NT$69.8 billion for home care workers, per the report's notes) is already included in the NT$703.6 billion has not been confirmed, so a separate "doubled out-of-pocket" scenario is run.
"""
import numpy as np

NHE_YI = 18897.0; NHE_PC = 80719.0; HH_YI = 7036.0
SALARY = 760632.0
POP65, USE65 = 15.7, 39.8
POP1564, USE1564 = 71.7, 54.8


def med_params(surv_table, k=0.03, retire=65, end=100):
    pop = NHE_YI * 1e8 / NHE_PC
    pc = HH_YI * 1e8 / pop                       # out-of-pocket per person per year (NT$)
    avg = pc / SALARY                            # as a multiple of annual income
    rel65, rel_work = (USE65 / POP65), (USE1564 / POP1564)
    # survivor-weighted average out-of-pocket at 65+ = avg * rel65
    ages = np.arange(retire, end)
    lx = np.ones(len(ages))
    for i in range(1, len(ages)):
        lx[i] = lx[i - 1] * (1 - min(max(surv_table[ages[i - 1]], 0.0), 1.0))
    shape = np.exp(k * (ages - retire))
    m0 = avg * rel65 / float((lx * shape).sum() / lx.sum())
    return dict(per_capita_yuan=pc, avg_rel=avg, rel65=rel65, rel_work=rel_work,
                med_scale=m0, med_work=avg * rel_work, med_k=k)


if __name__ == "__main__":
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import calibrate_real as cr
    from die_with_zero_model import Params
    q, _, _ = cr.build_mortality(Params())
    r = med_params(q)
    print(f"每人每年民眾自付 {r['per_capita_yuan']:,.0f} 元 = 年收入的 {r['avg_rel']:.4f} 倍")
    print(f"相對係數：65+ {r['rel65']:.2f} 倍、15–64 歲 {r['rel_work']:.2f} 倍")
    print(f"med_work = {r['med_work']:.4f}（約 {r['med_work']*SALARY:,.0f} 元）；65 歲 med_scale = {r['med_scale']:.4f}"
          f"（約 {r['med_scale']*SALARY:,.0f} 元），每年成長 {r['med_k']:.0%}")
    for a in (65, 75, 85, 95):
        print(f"  {a} 歲平均自付 {r['med_scale']*np.exp(r['med_k']*(a-65)):.3f}（{r['med_scale']*np.exp(r['med_k']*(a-65))*SALARY:,.0f} 元）")
