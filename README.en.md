# Die with Zero Life-Cycle Model (Taiwan Calibration)

[繁體中文](README.md) | English

> **Disclaimer: for research and teaching only. Nothing here is investment, insurance or retirement-planning advice.** The "optimal consumption" and "annuitization share" produced by the model are mathematical results under the stated assumptions, not recommendations for any individual.

## Research question

This project turns the idea in Bill Perkins' *Die with Zero* into a computable model. If the goal is to maximize lifetime "experience utility" rather than to leave the most wealth, what do the optimal consumption path, annuitization share and equity share look like when longevity risk, market risk, and medical and long-term-care (LTC) costs all exist? How far is that from a fixed rule such as the 4% rule?

## Method

- Backward induction (dynamic programming). State: (age, wealth; the LTC version adds disability status). Decisions: (annual consumption, equity share; the annuitization share at age 65).
- Returns use fixed random scenarios (common random numbers). Historical returns (Taiwan TWSE, JST long-run data) are used for sensitivity checks.
- Mortality: the Ministry of the Interior's 2024 (ROC year 113) abridged life table, extrapolated with a Gompertz curve beyond age 85.
- Amounts are in units of "annual working-life income".
- Core model files:
  - [die_with_zero_model.py](die_with_zero_model.py): base model (experience utility, memory dividend, bequest weight, Gompertz mortality)
  - [die_with_zero_annuity.py](die_with_zero_annuity.py): a lifetime real annuity can be bought at 65
  - [die_with_zero_ltc.py](die_with_zero_ltc.py): LTC disability state
  - The other `*.py` files are per-chapter experiments, diagnostics and robustness checks. The chapter mapping is in the table in [REPRODUCE.md](REPRODUCE.md).

## Main findings

Full report: [English translation](docs/report.md) (IMRaD format) and the [Traditional Chinese original](docs/report.zh-TW.md), which is the authoritative text and the one the reconciliation tools read. For a short overview start with [docs/summary.en.md](docs/summary.en.md) (model, calibration, findings, glossary of Chinese output labels). The summary below is indicative; numbers and conditions are as stated in the report.

The book's claim holds "conditionally". Under a global sensitivity analysis (150 random parameter draws) the findings fall into three tiers:

- **Robust**: under the same utility function, dying with zero beats the optimized benchmark rule. The equivalent-annual-consumption gap is positive in every draw, with a median of about 5.2% ([run_sens_global_ce.txt](run_sens_global_ce.txt)). "Higher welfare than the 4% rule" is internal consistency within the model, not validation against the real world.
- **Conditional**: the annuitization share and the gap in depletion rates depend mainly on risk aversion gamma and the minimum living consumption. With a fair-priced annuity and a 22-year sample, the annuitization share is about 2%, 31% and 68% for gamma = 1, 2, 4 ([run_verify_summary_fixalpha.txt](run_verify_summary_fixalpha.txt)).
- **Requires more extreme parameters**: net-worth peak at ages 45–60, and giving to children early.

Also: out-of-pocket medical costs raise the depletion rate by 7 to 11 percentage points; LTC disability lowers the annuitization share at gamma = 2 (cause not verified); a "5% real equity return" is a pessimistic setting, not a neutral one.

**The report has not been externally peer reviewed, and it is not advice for any individual.**

## Getting started

```powershell
pip install -r requirements.txt
python -X utf8 run_all.py --list              # list all experiments and their chapters
python -X utf8 run_all.py --chapter 3.20      # run one chapter only (faster)
```

- Requires Python 3.13 and numpy / scipy / pandas / matplotlib (versions in [requirements.txt](requirements.txt)).
- A full rerun takes hours, and multiprocessing scripts use all CPU cores.
- Output goes to `rerun_out/` and never overwrites the existing `run_*.txt` files.
- Reproducibility details and items that cannot be rerun in one step: [REPRODUCE.md](REPRODUCE.md).
- **Rerun verification**: on 2026-12-02 the 38 registered scripts were rerun in a fresh clone and a fresh venv (package versions as in `requirements.txt`) and compared with the outputs in the repo. The remaining scripts are identical line by line, or differ only in multiprocessing line order or timing. In `convergence`, the "C group" annuitization-share lines differed from the old output (the old file predates an annuity discount-rate fix and has been replaced with the rerun result; the depletion rates and welfare gaps cited in report section 3.11 are unaffected). `merton_diag` had its fifth configuration removed (it needs about 19 GiB of memory) and its output was regenerated. See [REPRODUCE.md](REPRODUCE.md).
- Without `data/twse_taiex_tr_monthly.csv`, these 10 scripts cannot be rerun: `build_long_returns`, `test_gamma_health`, `test_annuity_load`, `book_claims_test`, `med_rerun`, `test_ltc`, `diag_ushape`, `diag_cmin`, `diag_med_ushape`, `convergence`.

## Which output files count

The root directory has many `run_*.txt` files. They are the scripts' outputs and the basis of the report's numbers. When several versions share a name, the latest wins:

`*_fixltcF` > `*_fixalpha` > no suffix.

Older suffixed files predate the fixes (annuity discount rate, fair price of LTC annuity) and **should not be cited**. See [REPRODUCE.md](REPRODUCE.md) and [docs/reconcile.md](docs/reconcile.md).

## Data and licensing

- **Code and original text**: MIT, see [LICENSE](LICENSE).
- **Data in `data/`** comes from the Ministry of the Interior, DGBAS, the Central Bank and the JST Macrohistory Database. Each has its own terms and is **outside the MIT license**.
  - JST (`data/jst/JSTdatasetR6.dta`): CC BY-NC-SA 4.0, non-commercial use only, attribution required. Citations are in [data/SOURCES.md](data/SOURCES.md).
  - Ministry of the Interior, DGBAS and Central Bank data: published under each agency's open-data statement (attribution required); details and checked dates are in [data/SOURCES.md](data/SOURCES.md).
  - Taiwan Stock Exchange return index: **not distributed with this repo** (republishing requires the exchange's consent). Rebuild `data/twse_taiex_tr_monthly.csv` yourself following [data/SOURCES.md](data/SOURCES.md); about 10 scripts depend on it (list above).
  - Please verify each source's terms before reuse or redistribution.

## Citation

See [CITATION.cff](CITATION.cff) ("Cite this repository" on the GitHub page). The report is not peer reviewed; please say so when citing.

## Known limitations

- The original report lives in Claude Docs. [docs/report.zh-TW.md](docs/report.zh-TW.md) is an export snapshot from 2026-12-01 (two embedded charts replaced by placeholders). The reconciliation tool in [docs/reconcile.md](docs/reconcile.md) only guarantees that the report's numbers appear in the output files, not that the model is correct.
- A single rational household, a known mortality distribution, a fixed utility-function shape, no tax system or policy changes.
- Conclusions are sensitive to risk aversion, the discount rate and return levels. Do not rely on the baseline scenario alone.
- Real bond returns count only the coupon (prior year-end 10-year government bond yield minus that year's CPI) and exclude price volatility, which understates bond risk.
- Two single figures (average monthly Labor Insurance old-age annuity, per-capita annual total wages) come from media reports and were not checked against the original files. The age distribution and growth rate of out-of-pocket medical costs are assumptions, not official data.
- `merton_diag.py` had its densest-grid configuration (about 19 GiB) removed and now runs 4 configurations. The original "same-sample optimal share" column had a sign error and was recomputed by `merton_same_sample.py`.
- No external peer review.
