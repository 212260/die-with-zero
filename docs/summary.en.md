# English summary for reviewers

This page is for readers who do not read Traditional Chinese. It summarizes the model, the calibration, the findings and where to look in the code. **The authoritative text is the Chinese report ([report.zh-TW.md](report.zh-TW.md)); an English translation is in [report.md](report.md); the numbers below are taken from it and from the `run_*.txt` outputs.** The report has not been externally reviewed. For research and teaching only; not investment, insurance or retirement-planning advice.

## 1. Question

Bill Perkins' *Die with Zero* argues that people should spend their money on valuable experiences and end life with close to zero wealth. The book does not discuss medical or long-term-care (LTC) costs, and it does not test its rules against official data. This project asks: under Taiwan calibration, with longevity, market, medical and LTC risk, do the book's main rules hold, and how do the optimal consumption path, annuitization share and equity share compare with a fixed rule such as the 4% rule?

## 2. Model (see `die_with_zero_model.py`, class `Params`)

- **Horizon and state**: ages 30 to 100 (death certain at 100). State is (age, wealth); the LTC version adds a disability state. Amounts are in units of annual working-life income; returns are real.
- **Decisions**: annual consumption and equity share each year; at 65, the share of wealth converted into a lifetime real annuity (`die_with_zero_annuity.py`).
- **Solution**: backward induction on a wealth grid, with fixed random return scenarios (common random numbers). Exact solves can use all historical return years with equal weights (`exact_hist=True`) to remove sampling noise. Results are then simulated over 20,000 paths.
- **Utility per period**: `enjoyment(age) × u(c)`, where `u(c) = ln c + A` if gamma = 1, otherwise `(c^(1-γ) − 1)/(1−γ) + A` (A = 2 shifts utility so that being alive is worth something).
  - `enjoyment(age)` = health factor × memory-dividend weight. The health factor is a logistic decline from 1 to a floor of 0.30, centered at age 72 (scale 8). The memory dividend adds up to +30% weight at age 30, declining linearly to 0 at age 100.
  - Bequest utility is `b × ln(1 + W)`; `b = 0` means "die with zero". A gift module (`gift_on`) allows gifts to children in a window when the child is 26–35.
- **Constraints and baseline values**: minimum living consumption `cmin = 0.25`; post-65 pension 0.4; discount factor 0.98; stock real return 5% (sd 17%), bond 1.0% (sd 5%) in the baseline; these are replaced by historical returns in the robustness checks.
- **Mortality**: the Ministry of the Interior 2024 (ROC year 113) abridged life table, with a Gompertz extrapolation for ages 85–99 (fitted on 65–84 and checked against official life expectancy at 65). A pure Gompertz option exists when no table is passed.
- **Medical costs**: out-of-pocket spending at 65 scaled to national health-expenditure data, growing 3% a year after 65 (an assumption), with a lognormal shock (`med_sigma`) discretized by Gauss–Hermite nodes.
- **LTC disability** (`die_with_zero_ltc.py`): annual onset probability calibrated at 65 and growing exponentially with age (rate 0.08, an assumption); disabled people have mortality multiplied by `ltc_mort` (default 2.0, an assumption) and pay an annual care cost.
- **Benchmark rule**: a 4%-rule-style withdrawal, and an "optimized benchmark" under the same utility for a like-for-like welfare comparison.

## 3. Calibration data (`data/SOURCES.md`)

Ministry of the Interior life tables; DGBAS CPI and household income and expenditure survey; Central Bank 10-year government bond yield; Taiwan Stock Exchange total-return index (not distributed in the repo); Ministry of Health and Welfare national health-expenditure statistics; JST Macrohistory Database for cross-country long-run returns. Parameters with **no Taiwan data** (risk aversion gamma, time-discount lam, altruism weight, disability parameters) are assumed ranges, not estimates.

## 4. Main findings (report Section 3; headline numbers)

The book's claim holds **conditionally**. Under a global sensitivity analysis of 150 random parameter draws (Section 3.14):

| Tier | Finding |
| --- | --- |
| Robust | Die-with-zero beats the optimized benchmark under the same utility: the equivalent-annual-consumption gap is positive in all 150 draws, median about 5.2% (`run_sens_global_ce.txt`). "Higher welfare than the 4% rule" is internal consistency of the model, not validation against real welfare. |
| Conditional | The annuitization share is driven mainly by gamma and the consumption floor. With a fair-priced annuity and a 22-year Taiwan sample, gamma = 1, 2, 4 give about 2%, 31%, 68% (54-year sample: about 31%, 72%, 85%). Depletion probability after retirement is higher under die-with-zero than under the 4% rule only in about 22% of the global draws; it depends heavily on how the safety net is treated (a free safety net flatters spending). |
| Needs more extreme parameters | A net-worth peak at ages 45–60 appears in about 15% of draws (needs high lam and low gamma). Early giving to children dominates in about 31% of draws and needs a high altruism weight, high equity returns and a youth bonus. |

Other results: out-of-pocket medical costs raise the depletion rate by 7 to 11 percentage points; LTC disability lowers the annuitization share at gamma = 2 (cause not verified; care cost, not higher mortality, is the likely driver); the "5% real equity return" is pessimistic, not neutral: its geometric mean is only 1.99% in the 22-year sample.

## 5. Where I am least sure (feedback welcome)

1. The fair-price annuity is the model's own price; there is no Taiwan quote for a 65-year-old lifetime annuity, and results are sensitive to loading and the discount rate.
2. The utility function, the health and memory-dividend shapes, and the age profile and 3% growth of medical costs are assumptions.
3. Bond real returns count only the coupon (prior year-end yield minus CPI), ignoring price risk.
4. A single household is simulated, so the safety net is free insurance; when shortfalls carry a cost the depletion-rate conclusion shrinks or reverses (Section 3.22).
5. Whether the three-tier framing over-reads the results.

## 6. Reading guide

| What | Where |
| --- | --- |
| Model equations | `die_with_zero_model.py` (`util`, `enjoyment`, `surv`, `solve`) |
| Annuity and LTC extensions | `die_with_zero_annuity.py`, `die_with_zero_ltc.py` |
| Chapter-to-script-to-output table | [REPRODUCE.md](../REPRODUCE.md) |
| Global sensitivity | `sens_global.py`, `sens_global_ce.py` |
| Merton comparison | `merton_diag.py`, `merton_same_sample.py` |
| Rerun everything | `python -X utf8 run_all.py --list` |

Comments and docstrings in the three core model files (`die_with_zero_model.py`, `die_with_zero_annuity.py`, `die_with_zero_ltc.py`) are in English. Comments in the experiment scripts, the printed output labels and plot titles, and the report are still in Traditional Chinese; variable and function names are in English. Glossary for output labels:

| Chinese | English |
| --- | --- |
| 耗盡率 | depletion rate (share of simulated paths whose wealth runs out) |
| 年金化比例 | annuitization share at 65 |
| 下限 / 最低生活消費 | consumption floor (`cmin`) |
| 加價 | annuity loading (price markup over the fair price) |
| 等價年消費差 | equivalent-annual-consumption gap |
| 剩零 | die with zero |
| 失能 / 照護費 | disability / care cost |
| 風險趨避 | risk aversion (gamma) |
| 記憶紅利 | memory dividend |
| 安全網 | safety net (floor consumption provided when wealth is exhausted) |
