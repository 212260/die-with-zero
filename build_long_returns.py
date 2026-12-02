"""
Builds a longer real-return sample (1972-2025, 54 years); for education and research only; not investment advice.

Equities:
  2004-2025: TWSE "capitalization-weighted total return index" (dividends included), same as before.
  1971-2003: no official total-return index; only the capitalization-weighted price index (no dividends), year-end close (1966=100),
             plus an "assumed annual dividend yield" d. d is estimated as the average of
             "total-return index annual return - price index annual return" over 2004-2024 (an extrapolation assumption for the early period).
Safe asset (bonds):
  1995-2025: prior year-end 10-year government bond yield (same as before).
  1972-1994: no 10-year yield; use the prior year-end central bank rediscount rate + spread;
             spread = average of "10-year yield - rediscount rate" at year-end 1994-2024.
Inflation: DGBAS CPI annual change.
"""
import csv, os
import numpy as np

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
# Year-end close of the capitalization-weighted price index (1966=100); source: Wikipedia TAIEX entry (reproducing TWSE data; not a TWSE original file)
PRICE = {1966: 100.00, 1967: 105.76, 1968: 106.63, 1969: 110.30, 1970: 123.38, 1971: 135.13, 1972: 228.03,
         1973: 495.45, 1974: 193.06, 1975: 330.08, 1976: 372.20, 1977: 450.44, 1978: 532.43, 1979: 549.55,
         1980: 558.45, 1981: 551.03, 1982: 443.57, 1983: 761.92, 1984: 838.07, 1985: 835.12, 1986: 1039.11,
         1987: 2339.86, 1988: 5119.11, 1989: 9624.18, 1990: 4530.16, 1991: 4540.55, 1992: 3377.06, 1993: 6070.56,
         1994: 7111.10, 1995: 5158.65, 1996: 6933.94, 1997: 8187.27, 1998: 6418.43, 1999: 8448.84, 2000: 4743.94,
         2001: 5551.24, 2002: 4452.45, 2003: 5890.69, 2004: 6139.69, 2005: 6548.34, 2006: 7823.72, 2007: 8506.28,
         2008: 4591.22, 2009: 8188.11, 2010: 8972.50, 2011: 7072.08, 2012: 7699.50, 2013: 8611.51, 2014: 9307.26,
         2015: 8338.06, 2016: 9253.50, 2017: 10642.86, 2018: 9727.41, 2019: 11997.14, 2020: 14732.53,
         2021: 18218.84, 2022: 14137.69, 2023: 17930.81, 2024: 23035.10}


def rd(name):
    with open(os.path.join(D, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build(div=None):
    cpi = {int(r["year"]): float(r["yoy_pct"]) / 100 for r in rd("cpi_annual.csv")}
    y10, rediscount = {}, {}
    for r in rd("cbc_rates.csv"):
        y = int(r["roc_year"]) + 1911
        rediscount[y] = float(r["col1_rediscount"]) / 100
        try:
            y10[y] = float(r["col8_10y_gov_yield"]) / 100
        except ValueError:
            pass
    tr = {r["month"]: float(r["index"]) for r in rd("twse_taiex_tr_monthly.csv")}
    tr_ret = {y: tr[f"{y}-12"] / tr[f"{y-1}-12"] - 1 for y in range(2004, 2026)
              if f"{y}-12" in tr and f"{y-1}-12" in tr}
    gap = [tr_ret[y] - (PRICE[y] / PRICE[y - 1] - 1) for y in range(2004, 2025)]
    d_est = float(np.mean(gap))
    d = d_est if div is None else div
    spread = float(np.mean([y10[y] - rediscount[y] for y in range(1994, 2025) if y in y10 and y in rediscount]))
    out = []
    for y in range(1972, 2026):
        nom_e = tr_ret[y] if y in tr_ret else PRICE[y] / PRICE[y - 1] - 1 + d
        safe = y10[y - 1] if (y - 1) in y10 else rediscount[y - 1] + spread
        out.append((y, (1 + nom_e) / (1 + cpi[y]) - 1, (1 + safe) / (1 + cpi[y]) - 1))
    return out, d_est, spread


if __name__ == "__main__":
    out, d_est, spread = build()
    yrs = np.array([o[0] for o in out]); eq = np.array([o[1] for o in out]); bd = np.array([o[2] for o in out])
    print(f"估計股利率 d={d_est:.2%}（2004–2024 報酬指數 − 股價指數）；重貼現率→十年期利差={spread:.2%}")
    for lo, hi in ((1972, 2025), (1972, 2003), (2004, 2025), (1995, 2025)):
        m = (yrs >= lo) & (yrs <= hi)
        print(f"{lo}–{hi} n={m.sum():2d}  股票實質 平均={eq[m].mean():6.2%} 幾何={np.exp(np.log1p(eq[m]).mean())-1:6.2%} "
              f"標準差={eq[m].std(ddof=1):6.2%} 最差={eq[m].min():6.1%}({yrs[m][eq[m].argmin()]}) | "
              f"安全資產 平均={bd[m].mean():6.2%} 標準差={bd[m].std(ddof=1):5.2%} 最差={bd[m].min():6.1%}({yrs[m][bd[m].argmin()]})")
    for dd in (0.01, 0.02, 0.04):
        o, _, _ = build(dd); e = np.array([x[1] for x in o])
        print(f"  d={dd:.0%} → 1972–2025 股票實質平均={e.mean():.2%}")
    with open(os.path.join(D, "long_real_returns.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["year", "real_equity", "real_safe"])
        for y, e, b in out:
            w.writerow([y, f"{e:.5f}", f"{b:.5f}"])
    print("已寫入 data/long_real_returns.csv")
