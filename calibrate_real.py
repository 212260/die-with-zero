"""
Calibrate with official data and rerun the Die with Zero model (for education and research only; not investment advice)

Data (all in ./data; sources in data/SOURCES.md):
  life113_total.csv           Ministry of the Interior 2024 (ROC 113) abridged life table (whole population, death probability at ages 0-84; 85+ is an open interval)
  cpi_annual.csv              DGBAS Price Statistics Monthly, No. 670: annual CPI change (1971-2025)
  cbc_rates.csv               Central Bank: 10-year central government bond secondary-market yield (year-end)
  twse_taiex_tr_monthly.csv   TWSE: capitalization-weighted total return index (dividends reinvested, month-end values)

What is calibrated:
  1. Mortality: official data for ages 0-84; ages 85-99 extrapolated with a Gompertz fitted on 65-84
  2. Real equity return: annual return of the total-return index minus CPI (bootstrap, preserving fat tails and correlation)
  3. Real bond return: prior year-end 10-year yield minus that year's CPI (coupon only, no price volatility, so bond volatility is understated)
  4. Retirement pension: average Labor Insurance old-age annuity NT$19,312/month versus average annual total salary NT$760,632 (ROC year 114), about 0.30
Still assumptions: initial wealth, time preference, enjoyment-capacity curve, memory dividend, utility function (log).
"""
import os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dataclasses import replace
from die_with_zero_model import Params, DPPolicy, RuleOfThumb, simulate
import die_with_zero_annuity as ann

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")


def read_csv(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_mortality(p):
    rows = read_csv("life113_total.csv")
    q = {int(r["age"]): float(r["qx"]) for r in rows}
    ages = np.arange(65, 85)
    slope, icpt = np.polyfit(ages, np.log([q[a] for a in ages]), 1)
    for a in range(85, p.end + 1):
        q[a] = min(0.9999, float(np.exp(icpt + slope * a)))
    # Validation: compute life expectancy at 65 from this table and compare with the official 20.41
    s, e65 = 1.0, 0.0
    for a in range(65, 100):
        s_next = s * (1 - q[a]); e65 += (s + s_next) / 2; s = s_next
    return q, e65, slope


def build_returns():
    cpi = {int(r["year"]): float(r["yoy_pct"]) / 100 for r in read_csv("cpi_annual.csv")}
    y10 = {}
    for r in read_csv("cbc_rates.csv"):
        try:
            y10[int(r["roc_year"]) + 1911] = float(r["col8_10y_gov_yield"]) / 100
        except ValueError:
            pass
    idx = {}
    for r in read_csv("twse_taiex_tr_monthly.csv"):
        ym = r["month"]
        idx[ym] = float(r["index"])
    out = []
    for y in range(2003, 2026):
        e0, e1 = idx.get(f"{y-1}-12"), idx.get(f"{y}-12")
        if e0 is None or e1 is None or y not in cpi or (y - 1) not in y10:
            continue
        r_eq = (1 + (e1 / e0 - 1)) / (1 + cpi[y]) - 1
        r_bd = (1 + y10[y - 1]) / (1 + cpi[y]) - 1
        out.append((y, r_eq, r_bd))
    return out


def stats(name, r, p):
    Cl = r["C"][p.retire - p.start:]
    ok = ~np.isnan(Cl)
    low = (Cl[ok] < 0.5).mean()
    print(f"{name:<28} 福利={r['welfare'].mean():7.2f}  遺產中位數={np.median(r['bq']):5.2f}  "
          f"耗盡率={r['exhausted'].mean():5.1%}  退休後低消費(<0.5)占存活年數={low:5.1%}")


def main():
    base = Params()
    q, e65, slope = build_mortality(base)
    print(f"[死亡率] 官方 113 年 e65=20.41；本模型用官方表＋Gompertz 外推算得 e65={e65:.2f}；"
          f"85–99 歲外推斜率={slope:.3f}（每歲危險率放大 {np.exp(slope)-1:.1%}）")
    rets = build_returns()
    yrs = [x[0] for x in rets]
    eq = np.array([x[1] for x in rets]); bd = np.array([x[2] for x in rets])
    print(f"[報酬] 樣本 {yrs[0]}–{yrs[-1]}，共 {len(rets)} 年（實質報酬）")
    print(f"  股票(報酬指數)  平均={eq.mean():6.2%}  標準差={eq.std(ddof=1):6.2%}  最差={eq.min():6.2%}（{yrs[int(eq.argmin())]}）")
    print(f"  債券(公債殖利率-CPI) 平均={bd.mean():6.2%}  標準差={bd.std(ddof=1):6.2%}")
    print(f"  股債相關係數={np.corrcoef(eq, bd)[0,1]:5.2f}   （原先假設：股 5%/17%，債 1%/5%）")
    hist_all = np.column_stack([1 + eq, 1 + bd])
    pension = 19312 * 12 / 760632
    print(f"[年金] 勞保老年年金 19,312 元/月 ÷ 全年總薪資 760,632 元 = {pension:.2f}（對年收入比例）\n")

    real = replace(base, surv_table=q, hist=hist_all, pension=round(pension, 2))
    old = base

    print("== 1. 假設參數 vs 官方資料校準（同一套 DP，樣本內）==")
    pa = DPPolicy(old, "assume"); ra = simulate(old, pa)
    pr = DPPolicy(real, "real"); rr = simulate(real, pr)
    rule = RuleOfThumb(real); rrule = simulate(real, rule)
    stats("假設參數 / 剩零", ra, old)
    stats("官方校準 / 剩零", rr, real)
    stats("官方校準 / 傳統4%法則", rrule, real)

    print("\n== 2. 樣本外檢驗：用 2003–2014 報酬解模型，拿 2015–2025 報酬來模擬 ==")
    cut = [i for i, y in enumerate(yrs) if y <= 2014]
    train = replace(real, hist=hist_all[cut]); test = replace(real, hist=hist_all[len(cut):])
    pt = DPPolicy(train, "train")
    stats("前期解→後期測 / 剩零", simulate(test, pt), test)
    stats("前期解→後期測 / 4%法則", simulate(test, RuleOfThumb(test)), test)
    print(f"   前期 {len(cut)} 年股票平均 {eq[cut].mean():.2%}；後期 {len(eq)-len(cut)} 年 {eq[len(cut):].mean():.2%}")

    print("\n== 3. 壓力：實際多活 5 年 ==")
    stats("官方校準 / 剩零", simulate(real, pr, shift=5.0), real)
    stats("官方校準 / 4%法則", simulate(real, rule, shift=5.0), real)

    print("\n== 4. 年金選項（官方校準，價格公平 load=0 與 load=15%）==")
    for load in (0.0, 0.15):
        pol = ann.AnnuityPolicy(real, load, f"real-ann-{load}")
        r = ann.simulate_ann(real, pol)
        stats(f"可買年金 load={load:.0%}", r, real)
        print(f"    65 歲平均年金化比例={r['alpha'].mean():.0%}，F={pol.F:.1f}")

    print("\n== 5. 敏感度：退休年金替代率 ==")
    for pen in (0.2, 0.3, 0.5):
        q2 = replace(real, pension=pen)
        r = simulate(q2, DPPolicy(q2, "x"))
        stats(f"年金={pen:.1f}", r, q2)

    print("\n== 分年齡中位數消費（官方校準 / 剩零 vs 4%法則）==")
    ages = [45, 55, 65, 75, 85, 95]
    print("年齡          " + "  ".join(f"{a:>5}" for a in ages))
    for nm, r in (("剩零", rr), ("4%法則", rrule)):
        print(f"{nm:<12}" + "  ".join(f"{np.nanmedian(r['C'][a - real.start]):5.2f}" for a in ages))


if __name__ == "__main__":
    main()
