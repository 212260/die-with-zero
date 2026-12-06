# Die with Zero Life-Cycle Model: Research Report (IMRaD Version)

> **Translation and export note**: This is the English translation of the Chinese report [report.zh-TW.md](report.zh-TW.md), which is the authoritative text and the one the reconciliation tools read ([reconcile tools](reconcile.md)). The Chinese file was exported from the Claude Docs report "Die with Zero 生命週期模型研究報告（IMRaD 版）" (document revision rev 390, exported 2026-12-01 and re-checked 2026-12-02; the body was identical, apart from this note and the byline); the byline has been removed. Two embedded charts (`annuity_stress.py`, `safety_net.py`) were replaced by text placeholders in the export; their numbers are in `run_annuity_stress.txt` and `run_safety_net.txt`. Numbers in the report were transcribed by hand and then checked with the reconciliation tools; if the report and the program output disagree, `run_*.txt` and [REPRODUCE.md](../REPRODUCE.md) take precedence. **The rerun-verification status in the last bullet of Section 3.19 is as of when the report was written; a full rerun in a clean environment was done on 2026-12-02, see [REPRODUCE.md](../REPRODUCE.md).** Output files and code print Chinese labels; see the glossary in [summary.en.md](summary.en.md). The book's Chinese title is 《別把你的錢留到死》 (the Chinese edition of *Die with Zero*).

Nov 26, 2026

## Abstract

**Background:** The Chinese edition of *Die with Zero* argues for spending money on experiences and ending with zero, but the book does not discuss medical or long-term-care costs and does not test its claims against official data.

**Objective:** Taking this book as the backbone, test whether its main rules hold when calibrated to official Taiwan data, and whether out-of-pocket medical costs and long-term-care (LTC) disability change the conclusions.

**Methods:** A life-cycle dynamic program from age 30 to 100, with wealth and disability status as the state; calibrated to the Ministry of the Interior life table, DGBAS CPI, government bond yields, the Taiwan Stock Exchange (TWSE) return index and Ministry of Health and Welfare medical spending; after an exact solve, 20,000 paths are simulated and compared with the conventional 4% rule; robustness is checked with 22-, 31- and 54-year Taiwan samples, cross-country long-run returns (the JST database) and many scenarios.

**Results:** The lifetime welfare of "die with zero" is higher than that of the 4% rule in every scenario tested (a gap of +1.7 to +3.5 at a 5% real equity return), but the probability of running out of wealth after retirement is higher for die-with-zero, about 51% to 77% versus about 20% to 58% for the 4% rule (the endpoints of the ranges come from different scenarios and are given only for comparison) (this is a single-point result; only 22% of the parameter combinations in the global sensitivity analysis show it). Out-of-pocket medical costs raise the depletion rate by 7 to 11 percentage points. The annuitization share is dominated by the risk-aversion coefficient gamma (for gamma 1, 2, 4 it is about 2%, 31%, 68% in the 22-year sample and about 31%, 72%, 85% in the 54-year sample); LTC disability lowers the gamma=2 annuitization share (from 31% to 16%-26% in the 22-year sample and from 76% to 52%-71% in the 54-year sample; the 76% for 54 years includes official average medical cost, and without medical cost it is 72%), and the decrease may come from care costs (the cause is unverified); when the multiple on the disabled's mortality hazard is higher, a fairly priced annuity is, if anything, bought slightly more. The book's claim that "the optimal net-worth peak is at ages 45-60" appears in the model only with earlier retirement and a very high public pension, or a very high value of free time together with low risk aversion; otherwise the peak falls on the retirement date; "take the biggest risks when losses are small" refers to life choices and was not tested. The depletion rate is U-shaped in the annuity replacement rate: with no medical cost the bottom is at the minimum living consumption, after adding medical cost the bottom moves right, and under raw returns it falls monotonically. The memory dividend only slightly brings spending forward, and early giving to children depends mainly on the altruism weight. Under cross-country returns for the US, UK, Japan, Germany and a pooled 17-country sample, the welfare gap is still positive and the depletion rate is still above that of the 4% rule (gamma=1), but the size varies greatly with the return level (4.5%-41% under raw returns; 44%-53% after shifting to 5%). In an illustrative housing-liquidation experiment, housing equity of 10 times annual income converted to cash at age 75 lowers the depletion rate from 61.9% to 44.4% and halves the average shortfall, but the housing values are assumptions: the order of magnitude for all households is not unreasonable, and there are no figures for elderly households (Sections 3.17, 3.18). Rerunning with the monthly cost of a foreign caregiver compiled from the web (about 0.33 to 0.41 times annual income) leaves the direction unchanged; immediate-annuity quotes, the mortality hazard of the disabled and spouse data still could not be found. In the global sensitivity analysis of 150 draws of uncalibrated parameters, "die-with-zero lifetime welfare is higher than the 4% rule" holds in all of them, but this is internal consistency of the model (an optimized policy cannot lose); restated against a benchmark optimized under the same utility, the advantage of die-with-zero has a median of about 5.2% of annual consumption, and for the stronger of the two optimized benchmarks 52% of the draws reach 5% or more (Section 3.14); die-with-zero having a higher depletion rate than the 4% rule holds in only 22% of the draws (low gamma, high minimum living consumption), so the depletion-rate gap above is a result only under particular parameters (Section 3.14), and the gap shrinks or reverses when shortfalls carry a cost (Section 3.22). The shortfall metric shows that, with equity at 5% and medical cost added, about 62% to 72% of people have years in which they cannot afford minimum living consumption (about 37% for the 4% rule in the 22-year sample and about 46% in the 54-year sample) (Sections 3.15, 3.19). Follow-up tests after the committee review show: against the rule optimized under the same utility, the lifetime-utility advantage of die-with-zero shrinks to only about 3.7%-5.4% of annual consumption (3.7%-4.6% against the stronger of the two optimized benchmarks, 5.6%-8.9% against the 4% rule); after removing the enjoyment weights, the die-with-zero depletion rate falls from 62.0% to 40.1%; and two errors were fixed, in the annuity pricing discount rate and in the averaging of the annuitization share (earlier, those who died before 65 were also counted), and all annuitization figures were recomputed (Section 3.19).

**Conclusions:** The book's claim holds "conditionally"; the price and conditions depend on returns, risk aversion and medical cost. By global sensitivity, three tiers: the robust one is that die-with-zero still beats the optimized benchmark rule under the same utility (the equivalent-annual-consumption gap is positive in all 150 draws, median about 5.2%; "welfare higher than the 4% rule" is itself internal consistency of the model); the conditional ones are the annuitization share and the depletion-rate gap (mainly depending on gamma and the minimum living consumption); the ones that need more extreme parameters are a net-worth peak at ages 45-60 and early giving to children. "Time buckets" and "early giving to children" are only illustrative experiments (time buckets are highly simplified; the early-giving result depends mainly on the altruism weight, and the model is biased toward giving early); the formulas of the book's app were not obtained. This is a model for education and research and is not investment advice.

**Overview of main results.** The table below puts the main result of each chapter next to its reliability; the numbers in the later sections prevail, and this is only a summary.

| Question | Result of this study | Reliability and conditions | Section |
| --- | --- | --- | --- |
| Is the lifetime utility of die-with-zero higher than the benchmark optimized under the same utility? | The equivalent-annual-consumption gap is positive in all 150 global draws, median about 5.2% | An in-model result (measured by die-with-zero's own utility); "welfare higher" than the 4% rule is internal consistency of the model | 3.14 |
| Is the probability of depleting wealth after retirement higher for die-with-zero than for the 4% rule? | Single point (gamma=1, equity arithmetic 5%, official average medical cost included): 61.9% vs 36.6%; holds in only 22% of global draws; falls to 25.3% when the shortfall has a cost (kappa=4) | Conditional; highly sensitive to a "free safety net" and to the return level | 3.14, 3.22 |
| Annuitization share at 65 with a fairly priced annuity | gamma 1, 2, 4: about 2%, 31%, 68% in the 22-year sample; about 31%, 72%, 85% in the 54-year sample; with a 20% loading, gamma=2 falls to 7% and 37% | Determined mainly by gamma; the fair price is an upper bound, and there are no Taiwan data on actual quotes | 3.3, 3.21 |
| Is "equity 5%" a neutral setting? | No: the geometric return of an arithmetic 5% is only 1.99% in the 22-year sample and -3.35% in the 54-year sample; with the geometric mean locked at 5% the depletion rate falls to 22.8% and 17.0% | A pessimistic setting; the absolute depletion rate must be read together with the return level | 3.20 |
| How does LTC disability affect annuitization? | The gamma=2 annuitization share falls, possibly because of care costs; the disabled's mortality hazard is not the main cause (cause unverified) | The disability parameters have no Taiwan calibration data; the cause is unverified | 3.8, 3.9, 3.19 |
| Net-worth peak at ages 45-60 | Appears in only 15% of global draws (needs high lam and low gamma) | Needs more extreme parameters | 3.6, 3.14 |
| Early giving to children | In only 31% of global draws do more than half give; depends mainly on the altruism weight | Needs high b, high equity returns and a youth bonus | 3.5, 3.14 |

**Read this first: the most important limitations.** The full limitations are in Section 4.4; the following affect most of the conclusions and should be known before reading the results:

- **Key parameters cannot be calibrated with Taiwan data:** gamma, the free-time discount lam, the altruism weight and the disability parameters are assumed ranges; share-type results (such as 22% and 63%) hold "within the range I set" and are not real-world probabilities (Section 3.14).
- **The return samples are short and the setting is sensitive:** 22 or 54 years; "equity 5%" only locks the arithmetic mean, and the geometric return is low (Section 3.20).
- **Only one person is simulated, and the safety net is free insurance:** when shortfalls carry a cost, the depletion-rate conclusion shrinks or reverses (Section 3.22).
- **The annuity price is the model's own fair price:** there are no actual quotes for a lifetime annuity at 65 in Taiwan, and the results are sensitive to loading and the discount rate (Section 3.21).
- **"Higher welfare" is measured with die-with-zero's own utility function:** it is not a test against real wellbeing (Section 3.14).
- **The formulas of the book's app were not obtained:** they cannot be compared with the author's calculations.

## 1 Introduction

*Die with Zero* (the Chinese edition is titled 《別把你的錢留到死》) argues that one should spend a lifetime's money on valuable experiences rather than leave it unspent at death. Whether this holds depends on stock-market returns, how much consumption volatility a person can tolerate, how much one can still enjoy in old age, and medical and long-term-care spending. This study turns the idea into a life-cycle dynamic-programming model, calibrates it to official Taiwan data, and then uses robustness checks to see under which conditions the conclusions hold.

### 1.1 The book's claims and how this study tests them

This study is built around the book. I read the book as a PDF opened in the built-in browser: the table of contents, four forewords, the author's note, Chapters 1 to 9, the conclusion, the appendix and the notes, that is, the whole book; **the formulas of the book's app were not obtained**. The comparison below follows the book's own text (paraphrased in my own words); some parts that were first compiled from the summary page were misread and have been corrected. The book has nine "rules", and each corresponds to a testable part of the model:

| Rule (chapter) | The book's claim (paraphrased) | This study's test | Status |
| --- | --- | --- | --- |
| 1 Maximize your positive experiences (Chapter 1) | Life is the sum of experiences; the goal is fulfillment, not wealth | Utility = enjoyment capacity × u(consumption) (Section 2.1) | Built in as a premise; consumption smoothing and borrowing when young in Chapter 1 are not modeled |
| 2 Invest in life experiences early (Chapter 2) | Experiences generate a "memory dividend"; the total of later recollection can be as high as, or higher than, the original experience, and the earlier the experience the longer the tail | Sensitivity to the memory-dividend weight (Section 3.2) | Tested, but I use a simple form that adds weight when young, not the book's long-tail accumulation |
| 3 Aim to die with zero (Chapter 3); 4 Use tools to get there (Chapter 4) | Exactly zero is impossible but the direction is right; use a longevity calculator to estimate lifespan; longevity risk can be covered by annuities (annuity payouts may exceed the 4% rule), and with low risk tolerance buy an annuity or keep a buffer | Die-with-zero vs the 4% rule, annuitization share (Sections 3.1, 3.3, 3.4) | Tested |
| 5 Give money to children or charity when it makes the most difference (Chapter 5) | Inheritances arrive on average when children are about 60; ages 26-35 are best; the utility of money falls with the recipient's age (the book's example: 1 unit at age 30 is worth about 1.5 units at age 50); set aside the money for children first | Gift-window model (Section 3.5) | Illustrative experiment with important limitations |
| 6 Do not let life become routine (Chapter 6) | The saving rate should not be fixed, and one may even borrow when young; the ability to enjoy money declines with health (the "personal interest rate" rises with age); health is the biggest multiplier; the golden years are before 65 | Decline and floor of enjoyment capacity (Section 3.3); borrowing, income growth and health investment are not tested | Partly tested |
| 7 See life as different seasons (Chapter 7) | Time buckets of 5-10 years, listing the experiences wanted in each season (several, repeatable), with experiences concentrated on the younger side; how far they can be postponed is limited but not zero | Time-bucket model (Section 3.6) | Illustrative experiment; my version is highly simplified |
| 8 Know when to stop accumulating wealth (Chapter 8) | The net-worth peak is a date; the author's simulations put most people's optimal peak at ages 45-60; survival threshold = 0.7 × annual living cost × remaining years; after the peak spend more than you earn; spend more in the 50s than in the 60s | Net-worth and consumption peak ages (Section 3.6) | Tested; the results differ |
| 9 Take the greatest risks when the loss is smallest (Chapter 9) | Refers to the asymmetric risk of life choices such as career, moving and starting a business; the younger, the bolder; it is not portfolio allocation | Not tested (earlier mistakenly treated as the equity share) | Not tested |

The book only mentions medical and LTC costs briefly: Chapter 4 says that spending to prolong life near the end is reasonable when no bequest will be left, and Chapter 5 says that long-term-care insurance is cheaper than self-insurance. The book does not discuss out-of-pocket medical costs that keep rising after retirement, nor care costs when disabled; this is the gap this study fills (Sections 3.7-3.9). The appendix says the author's team has an app that computes a "fulfillment score" (inputs: health, free time, spending, income growth and returns); the formula is not public, I did not obtain it, and so cannot compare.

### 1.2 Related literature

The following is the empirical and theoretical work directly related to the book's claims. I only read search abstracts, not the full texts, and citations are limited to the abstracts:

- **Why the elderly do not spend down:** the model of [De Nardi, French and Jones (2010, *Journal of Political Economy*)](https://nber.org/papers/w15149) shows that the risk of medical spending and the risk of living longer than expected are important reasons why retirees hold on to wealth, and that medical spending rising with age encourages saving. This directly challenges the feasibility of "die with zero" and is the reason this study adds out-of-pocket medical cost and LTC disability.
- **The annuity puzzle:** theory predicts that retirees should buy many annuities, yet few do; the [NBER review by Hershfield et al.](https://mrdrc.isr.umich.edu/publication/the-annuity-puzzle-revisited/) summarizes explanations and policy. One common explanation is the bequest motive: buying an annuity spends the principal as well. This contrasts with the book's Rule 4 (buy an annuity if you fear running out).
- **Experiential consumption and happiness:** the questionnaires and experiments of [Van Boven and Gilovich (2003, *Journal of Personality and Social Psychology*)](https://cdn.vanderbilt.edu/vu-wp0/wp-content/uploads/sites/59/2011/05/06143905/to-do-or-to-have.pdf) find that experiential purchases make people happier than material purchases. This supports the objective function of Rule 1, but these are self-reported surveys and this model does not estimate the enjoyment weights.

The book's notes and text also cite the following studies directly related to this one (I only saw the book's paraphrase and did not read the originals):

- **Health and the marginal utility of consumption:** Finkelstein, Luttmer and Notowidigdo (2013, *Journal of the European Economic Association*), "What Good Is Wealth Without Health?"; Chapter 1 of the book uses it to support "the ability to enjoy money changes with health", which is also the theoretical basis of the "enjoyment capacity" weight in the model.
- **How old-age wealth is drawn down:** Hurd (1992), "Wealth Depletion and Life-Cycle Consumption by the Elderly", and Banerjee (2018, EBRI issue brief 447): retirees spend their wealth very slowly, which Chapter 3 of the book uses to say "everyone saves too much".
- **Taiwan evidence:** Chou, Liu and Hammitt (2003, *Journal of Public Economics*), "National Health Insurance and Precautionary Saving: Evidence from Taiwan", paraphrased in the book as people's saving falling after National Health Insurance began. This is consistent in direction with treating out-of-pocket medical cost as a motive for saving in this study, but I did not estimate the effect.
- **Buying time, bequests and giving to children:** Whillans et al. (2017, *PNAS*), spending money to buy time makes people happier; Wolff and Gittleman (2014) and Feiveson and Sabelhaus (2018), data on bequests and intergenerational wealth transfers, support Chapter 5's claim that "inheritances mostly arrive when the recipient is about 60".
- Chapter 3 of the book also cites Modigliani's life-cycle hypothesis, arguing that "the best time to run down your wealth is the day you die"; this is the same tradition as the dynamic program in this study, and the book's novelty is turning it into actionable advice.

Limits of this literature comparison: the sources are mostly US and in English; for the spending of elderly people in Taiwan I separately used DGBAS data (Section 3.1); I found no wealth-by-age data, and "not found" does not mean "nobody has done it".

### 1.3 Research questions

This study is exploratory and has no pre-registered hypotheses. Five questions, all around this book:

1. **RQ1 (Rules 3, 4):** Calibrated to official Taiwan data, how do the lifetime welfare and the probability of running out of wealth after retirement of the "die with zero" strategy compare with the conventional 4% withdrawal rule?
2. **RQ2 (Rule 4):** Under what conditions would a person choose to buy a lifetime annuity? How much do annuity price, risk aversion and late-life enjoyment capacity each matter?
3. **RQ3 (Rules 2, 5, 6, 7, 8):** Do the model's net-worth peak, consumption peak and time-bucket patterns agree with the book's claims? How large are the effects of the memory dividend and of early giving to children?
4. **RQ4 (risks the book does not discuss):** Do out-of-pocket medical cost and LTC disability change the conclusions above?
5. **RQ5 (robustness):** Are the results robust to the solution method (sampled or exact) and to the length of the historical sample (22 or 54 years)?

This is a model for education and research; it is not computed for anyone's assets and age and is not investment advice.

## 2 Methods

The model is a backward-induction dynamic program from age 30 to 100, calibrated with official Taiwan data; after an exact solve, 20,000 paths are simulated. All amounts are in units of annual working-life income (= 1), and returns are real.

### 2.1 Model

The state is (age, wealth). Each year the decisions are how much to consume and what share of wealth to put in equities (6 grid points, 0 to 100%). Borrowing is not allowed. The wealth grid has 160 points and the consumption grid 60. The sources of risk are age-specific mortality and random real returns on stocks and bonds.

| Idea in the book | How it is written in the model |
| --- | --- |
| The goal is lifetime experience, not wealth | Annual utility = enjoyment-capacity weight × u(consumption), summed and discounted at 0.98; u is CRRA, gamma=1 is log, plus a shift of 2 so that the utility of being alive is positive |
| Experiences have a shelf life | Enjoyment capacity declines with age, midpoint 72, scale 8, baseline floor 0.30 |
| Memory dividend | Experience weight is 30% higher when young, declining linearly to 0 (simple form) |
| Die with zero, giving early | Bequest utility weight b; b=0 is die with zero. For early giving see 2.5 and 3.5 |
| Use annuities for longevity risk | At 65 a share alpha of wealth can be turned into a lifetime real annuity, priced at the actuarially fair price × (1 + loading) |
| Annuities, social insurance | From 65, a fixed retirement annuity every year (baseline 0.30 times annual income), and a minimum living consumption of 0.25 |

The baseline initial wealth is 0.5 times annual income. The annuity decision is made at 65: the retirement period is solved once for each of a grid of annuity payment levels, and then the best share is chosen.

### 2.2 Official data and calibration

| Parameter | Calibrated value | Source |
| --- | --- | --- |
| Mortality | 2024 (ROC year 113) abridged life table, life expectancy at birth 80.77, at 65 20.41 years | Ministry of the Interior, Department of Statistics |
| Inflation | Annual CPI change, 1971-2025 | DGBAS Price Statistics Monthly, No. 670 |
| Bonds | 10-year government bond yield (prior year-end, minus that year's CPI), coupon only | Central Bank interest-rate statistics |
| Equities | Capitalization-weighted total return index (dividends included), 2004-2025 | Taiwan Stock Exchange API |
| Retirement annuity | Average Labor Insurance old-age annuity NT$19,312 per month ÷ annual total salary NT$760,632 = 0.30 | Bureau of Labor Insurance, DGBAS (as reported by the media; original files not read) |
| Out-of-pocket medical cost | Household-sector out-of-pocket NT$703.6 billion; NT$30,054 per person on average; NHI expenditure at 65+ is about 2.54 times the average | MOHW "National Health Expenditure, ROC Year 113", DGBAS National Statistics Bulletin No. 231 |
| LTC disability | Disability rate at 65+ about 16.47%; household out-of-pocket NT$108.6 billion; LTC-needing population about 892,000; wage of foreign home caregivers NT$21,000 per month | MOHW, Ministry of Labor (mainly media reports and search abstracts) |

Mortality at 85 and above is an open interval in the official table; I extrapolate it with a Gompertz fitted on ages 65-84. After the extrapolation, life expectancy at 65 is about 21.28 years, 0.87 years higher than the official figure.

**Assumptions that official data cannot calibrate:** initial wealth, time preference, the enjoyment-capacity curve, memory dividend, minimum living consumption, risk aversion gamma, the age distribution and dispersion of out-of-pocket medical cost, the age distribution of the disability rate, and the mortality hazard of the disabled. These are flagged in the results.

### 2.3 Return samples

Returns are historical bootstrap draws, preserving fat tails and the correlation between stocks and bonds. Three samples:

- **22 years (2004-2025):** equities use the official return index.
- **31 years (1995-2025): for 1995-2003 equities use, as in the 54-year sample, the price index plus an assumed dividend yield; from 2004 the official return index is used.**
- **54 years (1972-2025):** there is no official return index for 1972-2003, so equities use the year-end close of the capitalization-weighted price index (reproduced by Wikipedia, not a TWSE original file) plus an assumed dividend yield of about 4% (the average of the return index minus the price index over 2004-2024); for 1972-1994 the safe asset uses the prior year-end rediscount rate plus a 0.16% spread.

Arithmetic mean and standard deviation of real equity returns: 22 years 12.77%, 24.87%; 31 years 10.57%, 26.27%; 54 years 17.93%, 40.48%. All three samples are run at two levels, "raw" and "shifted to 5%"; the shift adds or subtracts a constant from the arithmetic mean, leaving the standard deviation unchanged, so the larger the standard deviation of a sample, the lower the geometric return after the shift.

### 2.4 Solution and simulation

- **Solution:** backward induction. The return expectation uses an "exact solve": it is computed directly from the returns of all historical years with equal weights, with no sampling. At first sampling was used (120 scenarios), and the results were unstable; see 3.11.
- **Simulation:** 20,000 paths, with the same random numbers as the 4% rule. After an exact solve only the noise of the simulated paths remains (about 0.3 percentage points), and 2 to 5 simulation seeds are used.
- **Conventional benchmark:** the 4% rule = save 15% during working life, 60% equities; from 65, annual consumption = retirement annuity + 4% of wealth at 65 (fixed in real terms); working-life consumption is 0.85 times income.
- **Annuity:** the price is the model's own fair price (mortality and the bond return; the discount rate is the sample mean bond return, but before 2026-11-26 the default 1% was mistakenly used; see 3.19); there is no actual Taiwan quote for a lifetime annuity at 65; the only products found were nominal annuities that do not accept applicants at 65.

### 2.5 Scenario extensions

**Out-of-pocket medical cost:** cash on hand pays medical cost first, and then consumption is decided. About 0.030 a year during working life; about 0.067 at 65, then growing 3% a year (about 0.121 at 85). Four scenarios: no medical cost, official average (no random shocks), add randomness (lognormal dispersion 1.0), doubled out-of-pocket.

**LTC disability:** everyone is healthy at 65, and afterwards there is a yearly probability of entering the disabled state, from which there is no recovery. When disabled, a care cost is paid each year, the mortality hazard is amplified, and enjoyment capacity may be discounted. Onset probability h(a) = h0 × exp(0.08 × (a − 65)), with h0 calibrated to the average disability rate at 65+ of 16.47% (about 0.95%). Care costs: "official out-of-pocket" 0.160 (household out-of-pocket NT$108.6 billion ÷ needing population 892,000 ÷ 760,632), "full cost of hired caregiver" 0.331 (foreign caregiver wage NT$21,000 × 12 ÷ 760,632, wages only), "full cost + halved enjoyment". The disabled's mortality hazard is amplified 2 times at baseline, and 1 and 3 times are also tested (each multiple recalibrates the onset probability to keep 16.47%). Care and medical costs that cannot be paid are treated as absorbed by the social safety net or family (cash on hand is 0 and consumption stays at the minimum living level).

**Early giving to children (Rule 5):** parents are altruistic; the utility of bequests and gifts is b × child-value multiplier × log(1 + amount), with the bequest weight and the gift weight set to the same b. Parents are 32 at the child's birth (assumption), the child's ages 26-35 are the parents' 58-67, and within the window each year 0/5/10/20/30/50% of wealth can be given. The child-value multiplier is 1 + boost before the child is 26 and 1 after 45; boost is an assumption. See 3.5 for details.

**Memory-dividend weight (Rule 2):** the share of extra weight on experiences when young is varied from 0 to 100%, looking only at behavioral indicators. See 3.2 for details.

**Labor supply and free time (Rules 6, 8):** each year one may choose full-time, part-time (income 0.5) or retired, moving only toward retirement, with choice available from age 40 and compulsory retirement at 70; free time is represented by multiplying enjoyment capacity by (1 − lam) when working full-time, and lam is an assumption. See 3.6 for details.

### 2.6 Metrics

- **Depletion rate:** the share of people whose liquid wealth falls below 0.05 in any year after retirement. People who bought an annuity convert their liquid wealth, so with an annuity the depletion rate cannot be used as a risk indicator.
- **Low-consumption share:** the share of surviving years after retirement with consumption below 0.5. With an annuity replacement rate of 0.5 it is mechanically 0 and cannot be used for comparison.
- **Welfare gap:** the difference in discounted lifetime utility between two policies. Welfare is not comparable across different gamma; behavioral indicators must be used.
- **Annuitization share:** the average share of wealth turned into an annuity at 65.
- **Disabled years with cash insufficient for minimum living:** among disabled years, the share of years in which cash on hand after paying medical and care costs is below the minimum living consumption; it shows how much the safety net absorbs.

### 2.7 Robustness checks

Multiple random seeds; a comparison of solve scenario counts of 120, 500, 1500 and the exact solve; three historical sample lengths; varying the minimum living consumption cmin to test the bottom of the depletion-rate U shape against the annuity replacement rate; multiples of the disabled's mortality hazard of 1, 2, 3; memory-dividend weights from 0 to 100%; the altruism weight b and the child youth bonus boost for early giving. There are also numerical validation (3.13), 150-draw global sensitivity (3.14), the shortfall metric (3.15), cross-country long-run returns (3.16) and the illustrative housing liquidation (3.17). Sensitivities not done: the growth rate of the disability onset rate, the growth rate of out-of-pocket medical cost, initial wealth, discounting.

## 3 Results

Unless stated otherwise, everything below is an exact solve, 22-year sample, equity shifted to 5%, annuity replacement rate 0.30, with simulation noise of about 0.3 percentage points (standard deviation across seeds). This noise reflects only the simulated paths and does not include the uncertainty of the historical sample itself. This chapter is organized by the book's rules: Sections 3.1-3.6 each test one or two rules, Sections 3.7-3.9 cover the medical and LTC risks the book does not discuss, and Sections 3.10-3.23 are supplements, robustness, numerical checks, illustrative extensions, data reinforcement and follow-up tests after the committee review.

### 3.1 Rules 3 and 4: die-with-zero vs the 4% rule, and the equity return level

The die-with-zero strategy has a higher depletion rate than the 4% rule at every equity level from 3% to 9%, but at the raw 12.77% return of the official sample it is lower instead (1.5% vs 2.6%); lifetime welfare is higher at every level, and the welfare gap widens as returns rise. At equity 5%, about 51% of people run out of wealth after retirement, against about 20% for the 4% rule.

| Real equity return | DP depletion rate | 4% rule depletion rate | DP low-consumption share | 4% rule low-consumption share | Welfare gap |
| --- | --- | --- | --- | --- | --- |
| 3% | 68.0% ± 0.3% | 27.4% ± 0.4% | 68.9% ± 0.2% | 35.5% ± 0.3% | +2.95 ± 0.01 |
| 5% | 51.3% ± 0.3% | 19.8% ± 0.3% | 47.5% ± 0.2% | 21.5% ± 0.3% | +3.50 ± 0.02 |
| 7% | 31.0% ± 0.6% | 13.2% ± 0.4% | 26.6% ± 0.3% | 11.7% ± 0.3% | +5.15 ± 0.03 |
| 9% | 14.4% ± 0.2% | 8.1% ± 0.2% | 11.7% ± 0.1% | 5.7% ± 0.1% | +7.84 ± 0.03 |
| 12.77% (raw mean of the official sample) | 1.5% | 2.6% | 1.3% | — | +14.73 |

The consumption path also changes with returns. At gamma=1 and equity 5%, median consumption is about 1.00 at 45 and falls to 0.31 at 85, the spending peak is at 53, and median bequest is 0. With the official sample's 12.77%, it is 1.26 at 45 and 3.17 at 85, the peak is at 75, and the median bequest is 14.22. At gamma=4 the path is much flatter (at 5%, 0.90 at 45 and 0.60 at 85).

**Comparison with the US data cited in Chapter 3 of the book:** the book notes that US retirees' consumption falls with age (BLS 2017: USD 65,000 a year at 55-64, USD 55,000 at 65-74, USD 42,000 at 75 and over, which with 55-64 as 1 is about 1, 0.85, 0.65), and that wealth is spent very slowly (EBRI 2018: among those with USD 500,000 or more in assets before retirement, only a median of 11.8% of assets is spent over about 20 years of retirement; those with a pension spend 4%, those without 34%). This is US data, not Taiwan's, and I compare the model with it directly (program book\_data\_check.py, output run\_book\_data\_check\_output.txt; exact solve, 22-year sample, no annuitization, a single seed):

| Scenario | Median consumption at 70 / at 60 | 80 / 60 | Median share of wealth spent by survivors from 65 to 85 |
| --- | --- | --- | --- |
| US data | about 0.85 | about 0.65 | about 11.8% for those with high assets |
| Equity 5%, gamma=1 (no medical / with medical) | 0.75 / 0.73 | 0.43 / 0.27 | 100% / 100% |
| Equity 5%, gamma=4 | 0.90 / 0.87 | 0.77 / 0.76 | 73% / 66% |
| Raw 12.77%, gamma=1 | 1.27 / 1.29 | 1.30 / 1.16 | 44% / 42% |
| Raw 12.77%, gamma=4 | 1.25 / 1.27 | 1.39 / 1.46 | 17% / 16% |

- **The direction of falling consumption with age matches the US data, but only at equity 5%:** gamma=4 is the closest (0.87-0.90, 0.76-0.77), gamma=1 falls too much; under raw returns (high returns), consumption instead rises with age.
- **The model spends wealth much faster than the US data:** at equity 5%, survivors spend 66%-100% of their wealth between 65 and 85, far above EBRI's 11.8%. Only "high returns plus high risk aversion" comes close (16%-17%), but the consumption path in that group rises. No set of parameters matches both US data points at once.
- **Interpretation:** this is consistent in direction with the book's claim that "real retirees save too much and spend too slowly" (the populations and settings on the two sides differ, so it cannot count as support): the model's optimal spending is much faster than real behavior. But the gap may also come from factors the model lacks (bequest motive, housing, joint household decisions), from differences between the US and Taiwan, and from the model parameters themselves. For the spending of elderly people in Taiwan see the comparison below; I did not find official data on wealth (net worth) by age.

**Comparison with Taiwan data:** DGBAS "ROC Year 114 Household Income and Expenditure Survey Report", Appendix Table 3 (average household income and expenditure per household by age group of the household head, 2025, [data source](https://www.stat.gov.tw/News_Content.aspx?n=3911&s=236589)), compiled in data/tw\_household\_by\_age\_114.csv (program tw\_age\_table.py):

| Household head's age | Households | Persons per household | Consumption per household (NT$) | Consumption per person (NT$) | Disposable income per household (NT$) | Saving rate | Health care per person (NT$) | Health care as share of consumption |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Overall average | 9.76 million | 2.69 | 920,397 | 342,155 | 1,210,367 | 24.0% | 48,165 | 14.1% |
| Under 30 | 350,000 | 2.74 | 904,097 | 329,962 | 1,157,695 | 21.9% | 39,948 | 12.1% |
| 30-34 | 510,000 | 3.06 | 1,026,981 | 335,615 | 1,365,453 | 24.8% | 42,519 | 12.7% |
| 35-39 | 740,000 | 3.18 | 1,072,068 | 337,128 | 1,364,140 | 21.4% | 41,270 | 12.2% |
| 40-44 | 1.00 million | 3.30 | 1,087,313 | 329,489 | 1,450,143 | 25.0% | 39,543 | 12.0% |
| 45-54 | 2.23 million | 3.21 | 1,073,702 | 334,487 | 1,413,327 | 24.0% | 40,127 | 12.0% |
| 55-64 | 2.24 million | 2.60 | 943,383 | 362,840 | 1,361,413 | 30.7% | 49,267 | 13.6% |
| 65 and over | 2.69 million | 1.90 | 651,950 | 343,132 | 761,522 | 14.4% | 70,074 | 20.4% |

- **Consumption per household at 65 and over is 31% lower than at 55-64, but most of it is smaller households:** persons per household fall from 2.60 to 1.90, and consumption per person is only 5% lower (0.95). The BLS 0.85 and 0.65 are per household and cut more finely; this Taiwan table has only one group for 65 and over, and cannot separate 65-74 from 75 and over, so it cannot be compared directly with the model's 70/60 and 80/60 ratios.
- **The average household aged 65 and over is still saving:** the saving rate is 14.4% (about NT$110,000 per household per year), against 30.7% at 55-64. This is in the same direction as the book's "retirees spend too slowly", and differs from the large drawdown of wealth predicted by the die-with-zero model. But the household survey does not include wealth, and saving is only the average gap between disposable income and consumption, which is not the same as a change in assets; there is also large variation among elderly households.
- **Sources of income:** households aged 65 and over have income from income sources of NT$852,646 per household, of which current transfers are NT$387,114 (45%): from private sources 119,666 (mainly children; only 52,155 for households aged 55-64), social-insurance benefits 181,202, from government 82,976; property income 79,557; imputed rent on owner-occupied housing 70,578. Support from children matters a great deal to elderly households, and the model does not have this.
- **Check of the medical calibration:** health care per person at 65 and over is NT$70,074, about 1.45 times the all-ages per-person figure, and 20.4% of consumption (14.1% overall). The medical setting in Section 2.5 gives a survivor-weighted average at 65 and over of about NT$76,000, close to the survey, but the survey's per-person figure at working ages is NT$40,000-49,000, so my 23,000 is low, and the age gradient is flatter than the 2.54 times I assumed. After recalibrating medical cost with the survey (med\_survey.py, output run\_med\_survey\_output.txt), the results hardly change: die-with-zero depletion rate at equity 5% is 61.5% (originally 61.9%), 4% rule 38.5% (originally 36.6%), and annuitization shares for gamma 1, 2, 4 are 1%, 30%, 77% (the same batch rerun with the NHE calibration gives 1%, 31%, 79%, new values after the annuity discount-rate and 65-survivor-average fixes).
- **Limitations:** only the single year 2025, one group for household heads aged 65 and over, household as the unit, no wealth; I did not find household net worth by age in Taiwan, nor statistics on bequests or gifts by age (the Ministry of Finance's estate-tax statistics have only counts and amounts: 184,262 returns filed in 2024, about 90.7% tax-exempt; this is a media report cited in a search abstract, and I did not read the original statistics).

### 3.2 Rule 2: memory dividend

The larger the memory dividend, the earlier the spending, but the effect is very limited. Raising the extra weight on experiences when young from 0 to 100% (median consumption at 35 only rises from 0.86 to 0.92) hardly moves the age of the spending peak, but median wealth at 65 falls by about 26% and the depletion rate rises by about 9 percentage points (gamma=1; at gamma=4 about 10% and 3.6 percentage points). Program memory\_dividend.py, output run\_memory\_dividend\_output.txt; exact solve, 22-year sample, equity 5%, no medical cost, annuity replacement rate 0.30, a single simulation seed. Welfare is not comparable across memory-dividend values (the weights change), so only behavioral indicators are examined.

| gamma | Memory dividend | Spending peak | Median consumption at 35 | at 45 | at 55 | at 65 | at 85 | Median wealth at 65 | Depletion rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0 | age 54 | 0.86 | 0.99 | 1.03 | 0.93 | 0.33 | 5.68 | 47.8% |
| 1 | 0.15 | age 54 | 0.87 | 1.00 | 1.02 | 0.89 | 0.32 | 5.34 | 49.7% |
| 1 | 0.30 (baseline) | age 53 | 0.89 | 1.00 | 1.03 | 0.86 | 0.31 | 5.06 | 51.3% |
| 1 | 0.60 | age 54 | 0.90 | 1.01 | 1.01 | 0.88 | 0.30 | 4.63 | 54.1% |
| 1 | 1.00 | age 52 | 0.92 | 1.01 | 1.02 | 0.83 | 0.30 | 4.22 | 56.7% |
| 4 | 0 | age 42 | 0.89 | 0.89 | 0.87 | 0.86 | 0.64 | 9.29 | 8.1% |
| 4 | 0.15 | age 43 | 0.89 | 0.89 | 0.86 | 0.86 | 0.62 | 9.09 | 8.7% |
| 4 | 0.30 (baseline) | age 37 | 0.89 | 0.90 | 0.87 | 0.86 | 0.60 | 8.92 | 9.3% |
| 4 | 0.60 | age 42 | 0.90 | 0.91 | 0.87 | 0.84 | 0.59 | 8.65 | 10.4% |
| 4 | 1.00 | age 36 | 0.92 | 0.90 | 0.88 | 0.82 | 0.58 | 8.39 | 11.7% |

- **The direction agrees with the book's "the earlier the better", and the magnitude is very small:** the consumption path in Section 3.1 should be determined mostly by the smoothness of log utility (a guess, not separately verified), and the memory dividend only pulls consumption forward a little.
- **The cost is in retirement wealth:** spending earlier means less wealth at 65, and so a higher depletion rate.
- **Changes in the age of the spending peak should not be read as a trend:** at gamma=4 the consumption path is very flat, and the highest point jumps between ages 36 and 43, which is only comparing numbers that barely differ.
- 0.30 is my assumed value and was not estimated from data; the results only show the size of its effect and cannot confirm how large the book's memory dividend is.

### 3.3 Rules 4 and 6: risk aversion, late-life enjoyment capacity and annuity demand

The higher gamma is, the larger the share bought as an annuity at 65. Raising the late-life enjoyment-capacity floor from 0.3 to 1.0 (no decline in old age) also raises the annuitization share, but its effect is smaller than that of gamma.

| gamma | Late-life enjoyment floor | Annuitization share at 65 | Welfare gain | Low-consumption share (no annuity → with annuity) |
| --- | --- | --- | --- | --- |
| 1 | 0.3 | 2% ± 0.1% | +0.003 ± 0.002 | 47.5% → 47.1% |
| 1 | 1.0 | 17% ± 0.1% | +0.094 ± 0.011 | 28.3% → 23.1% |
| 2 | 0.3 | 31% ± 0.2% | +0.140 ± 0.007 | 35.4% → 29.9% |
| 2 | 1.0 | 57% ± 0.0% | +0.598 ± 0.024 | 22.2% → 12.2% |
| 4 | 0.3 | 68% ± 0.1% | +1.331 ± 0.024 | 15.9% → 6.8% |
| 4 | 1.0 | 78% ± 0.0% | +2.816 ± 0.026 | 8.8% → 2.2% |

Raising the floor from 0.3 to 1.0 raises the annuitization share by 15, 26 and 10 percentage points at gamma 1, 2 and 4, while going from gamma 1 to 4 (floor 0.3) makes a difference of 66 percentage points. Note: welfare is not comparable across gamma.

### 3.4 Rule 4: annuity price

When the price is higher than the fair price, annuity demand falls, most noticeably at low gamma.

| Annuity loading | gamma=1 | gamma=2 | gamma=4 |
| --- | --- | --- | --- |
| 0% (fair) | 2% | 31% | 68% |
| 15% | 0% | 12% | 56% |
| 30% | 0% | 2% | 36% |

This is the model's own fair price, not an actual Taiwan quote. The only figure I found is Fubon's "Xin An e-Sheng immediate annuity insurance" (fixed-rate type, issue ages 18-64, 30-year term, minimum guarantee 25 years); a [news example](https://udn.com/news/story/7239/9452462) has a 35-year-old paying in NT$538,200 and receiving about NT$2,000 a month, and I back out an implied annual rate of about 0.9% to 2.1%, which is my own calculation and not a rate published by the company. This product does not accept applicants aged 65, is not a lifetime payout, and is a nominal annuity not adjusted for inflation, so it cannot be compared directly with the model's real annuity.

### 3.5 Rule 5: giving to children early

The book says to give when the children are 26 to 35 (Chapter 5), and gives an example of the utility of money falling with age (1 unit at age 30 is worth about 1.5 units at age 50), which roughly corresponds to boost=0.5; it also argues for setting aside the money for children first and spending the rest before death. This section adds "gifts during life" to the model (program early\_giving.py, output run\_early\_giving\_output.txt).

**Modeling:**

- Parents are altruistic: the utility of bequests and gifts is b × child-value multiplier × log(1 + amount), with the bequest weight and the gift weight set to the same b so that the comparison is fair.
- Parents are 32 at the child's birth (assumption), so the child's ages 26-35 correspond to the parents' 58-67; within the window each year 0/5/10/20/30/50% of wealth can be given.
- Child-value multiplier: 1 + boost before the child is 26, 1 after 45, declining linearly in between. boost is the assumption that "money received when the child is young is worth more"; 0, 0.25, 0.5, 1, 2 are tested. The multiplier for bequests is taken as 1 (assuming bequests mostly arrive after the child is 45).
- b is tested at 0.3 and 1.0. "Bequest only" is compared with "early gifts allowed", with welfare = own consumption utility + bequest utility + gift utility (all discounted).
- Exact solve, a single simulation seed; note: it was verified that with gifts switched off and b=0 the results equal the earlier ones (depletion rate 51.3%, earlier value 51.4%).

**Results (annuity replacement rate 0.30, no medical cost):**

| Sample | Equity level | b | boost | People who give | Average gift (multiple of annual income) | Welfare gain | Depletion rate (bequest only → gifts allowed) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 22 years | 5% | 0.3 | 0 | 0% | 0.00 | +0.0000 | 47.7% → 47.7% |
| 22 years | 5% | 0.3 | 1 | 1% | 0.07 | +0.0018 | 47.7% → 47.6% |
| 22 years | 5% | 0.3 | 2 | 12% | 0.42 | +0.0200 | 47.7% → 47.6% |
| 22 years | 5% | 1.0 | 0 | 43% | 1.36 | +0.0992 | 30.2% → 29.9% |
| 22 years | 5% | 1.0 | 1 | 93% | 6.72 | +1.2370 | 30.2% → 34.6% |
| 22 years | 5% | 1.0 | 2 | 93% | 10.87 | +3.5207 | 30.2% → 39.0% |
| 22 years | raw 12.77% | 0.3 | 0 | 33% | 4.96 | +0.0567 | 0.4% → 0.4% |
| 22 years | raw 12.77% | 0.3 | 1 | 65% | 11.83 | +0.5002 | 0.4% → 0.4% |
| 22 years | raw 12.77% | 0.3 | 2 | 85% | 17.78 | +1.3076 | 0.4% → 0.4% |
| 22 years | raw 12.77% | 1.0 | 0 | 91% | 22.45 | +2.3745 | 0.0% → 0.0% |
| 22 years | raw 12.77% | 1.0 | 1 | 93% | 35.53 | +6.9912 | 0.0% → 0.0% |
| 22 years | raw 12.77% | 1.0 | 2 | 93% | 45.00 | +12.7389 | 0.0% → 0.0% |
| 54 years | 5% | 0.3 | 0 | 0% | 0.00 | +0.0000 | 60.3% → 60.3% |
| 54 years | 5% | 0.3 | 2 | 6% | 0.15 | +0.0067 | 60.3% → 60.4% |
| 54 years | 5% | 1.0 | 0 | 22% | 0.62 | +0.0379 | 50.8% → 51.2% |
| 54 years | 5% | 1.0 | 1 | 93% | 4.48 | +0.8166 | 50.8% → 55.2% |
| 54 years | 5% | 1.0 | 2 | 93% | 8.18 | +2.6610 | 50.8% → 59.9% |

- **Whether to give early depends mainly on the altruism weight b, not on the youth bonus for children:** at b=0.3 and equity 5% almost nobody gives (only 12% at boost 2, 6% in the 54-year sample), while at b=1.0 even boost=0 has 43% (22 years) to 22% (54 years) giving. When wealth is high (raw 12.77%), 33%-91% give.
- **The cost:** own-consumption utility falls (−0.41 to −5.22 at b=1.0), and the depletion rate rises at the 5% level where assets are not abundant (22 years 30.2% to 34.6%-39.0%; 54 years 50.8% to 55.2%-59.9%). When wealth is high the depletion rate hardly changes.
- **Timing of gifts:** concentrated at parents' ages 61-64 (children 29-32); a larger boost moves it roughly earlier (at b=1.0 the average parent's age falls from 63.8 to 61.5, but 61.7 at boost=2 is slightly higher than at boost=1).
- Results including out-of-pocket medical cost are similar (for example 22 years, equity 5%, b=1.0, boost=1: welfare +1.11, depletion rate 55.4% to 59.5%).

**These results cannot be taken as evidence that "giving early is better", because the model has two built-in biases:**

1. The utility of each transfer is log(1 + amount), so splitting the same money into two gifts gives higher total utility than one gift, which is why there is still a welfare gain at boost=0.
2. Gift utility is computed in the year of the gift and bequest utility at death, so after discounting the weight of gifts is larger.

Both favor early giving. The more reliable finding is the opposite one: under these formulations, people with a low altruism weight and not-abundant assets still almost never give early. How much more money received by a young child is really worth (boost) and the parents' altruism weight b are both assumptions with no official data to calibrate them. In addition, the children's actual needs, gift taxes and the number of children are not modeled, and it was not tested in models with annuities or LTC disability.

### 3.6 Rules 7, 8, 9: time buckets, net-worth peak, risk-taking

**Rule 7 (time buckets).** The book's approach is to cut life into time buckets of 5-10 years and list the experiences wanted; experiences have age windows, and the more physically demanding ones are concentrated on the younger side. My simplified model (programs die\_with\_zero\_buckets.py, time\_buckets.py, output run\_time\_buckets\_output.txt): from age 30 one bucket every L years, each bucket holding a one-off experience that can only be done within that bucket's window (cost K = 0.05×L times annual income, experience utility = mu × (L/10) × enjoyment weight), and missed if the window passes without it. mu is an assumption (mu=1 is roughly "each unit of experience is worth 2.5 times ordinary consumption"), and 0.5, 1, 2 are tested. Exact solve, official average medical cost included, a single simulation seed.

| Sample and equity level | Bucket length L | mu | Average number of experiences per person | Depletion rate (baseline → with time buckets) | Median wealth at 65 (baseline → with time buckets) |
| --- | --- | --- | --- | --- | --- |
| 22 years, 5% | 5 | 0.5 | 4.95 | 62.0% → 65.1% | 5.37 → 5.25 |
| 22 years, 5% | 5 | 1 | 10.89 | 62.0% → 67.9% | 5.37 → 4.98 |
| 22 years, 5% | 10 | 0.5 | 3.01 | 62.0% → 65.7% | 5.37 → 5.23 |
| 22 years, 5% | 10 | 1 | 5.62 | 62.0% → 67.6% | 5.37 → 4.69 |
| 22 years, 5% | 10 | 2 | 5.68 | 62.0% → 68.1% | 5.37 → 4.73 |
| 22 years, 5% | 20 | 0.5 | 2.03 | 62.0% → 66.8% | 5.37 → 5.11 |
| 22 years, 5% | 20 | 1 | 3.08 | 62.0% → 68.6% | 5.37 → 4.68 |
| 22 years, raw 12.77% | 10 | 1 | 5.66 | 5.7% → 7.2% | 33.86 → 33.17 |
| 54 years, 5% | 10 | 1 | 5.63 | 70.0% → 75.3% | 3.70 → 3.12 |

- **When the value is high (mu≥1), almost every bucket is used by someone, mostly in the first one or two years of the window (the first bucket is an exception and is often done last):** the relative timing of the experience within the window (0 = first year) is mostly 0.00-0.18, consistent with the book's "do not put it off". When the value is low (mu=0.5), only a few people can afford the young buckets (at L=10, 8% for the first bucket and 41% for the second), and they do it late in the window.
- **The cost is not in the consumption path but in retirement wealth:** median consumption barely changes (0.95/0.85/0.25 to 0.90/0.80/0.25 at ages 45/65/85), median wealth at 65 falls, and the depletion rate rises by 3 to 7 percentage points when assets are not abundant, and by only 1 to 3 points when they are.
- **Bucket length matters very little:** L=5, 10, 20 give similar increases in the depletion rate when the total amount of experience is similar, and there is no signal at all about whether 5 or 10 years is better.
- **My simplification differs from the book:** in the book each period holds several experiences, repeatable, with a bell-shaped density concentrated on the left, and "how far they can be postponed is limited but not zero"; I use one experience per bucket, a hard window, and assumed values. So this is only an illustrative experiment.

**Rule 8 (net-worth peak).** The book says the author simulated dozens of fictional people; for most the optimal net-worth peak is at ages 45 to 60 (later for those in good health, earlier for those with fast income growth), after which they spend more than they earn; the older, the less they spend (50s > 60s > 70s). The details of the author's simulation are not public. Programs book\_claims\_test.py, peak\_test.py, outputs run\_book\_claims\_output.txt, run\_peak\_test\_output.txt (exact solve, 22-year sample, out-of-pocket medical cost at the official average, a single seed):

| Equity level | Scenario | gamma | Peak of median wealth | Peak of median consumption |
| --- | --- | --- | --- | --- |
| 5% | No medical | 1 | age 65 | age 53 |
| 5% | No medical | 4 | age 65 | age 37 |
| 5% | With medical | 1 | age 65 | age 53 |
| 5% | With medical | 4 | age 65 | age 40 |
| 12.77% | No medical | 1 | age 65 | age 75 |
| 12.77% | No medical | 4 | age 73 | age 81 |
| 12.77% | With medical | 1 | age 67 | age 76 |
| 12.77% | With medical | 4 | age 70 | age 88 |

Sensitivity of the net-worth peak to retirement age, annuity replacement rate and income growth (equity 5%, gamma=1):

| Retirement age | Annuity replacement rate | Income growth | Peak of median wealth | Peak of median consumption |
| --- | --- | --- | --- | --- |
| 60 | 0.3 | 0% | age 60 | age 51 |
| 65 | 0.3 | 0% | age 65 | age 53 |
| 70 | 0.3 | 0% | age 70 | age 56 |
| 65 | 0.5 | 0% | age 65 | age 57 |
| 65 | 0.7 | 0% | age 50 | age 54 |
| 70 | 0.7 | 0% | age 46 | age 58 |
| 65 | 0.3 | 1% / 2% / 3% | age 65 | ages 53 / 57 / 56 |

- **Different from the book's "ages 45-60":** in the model median wealth is almost always highest in the year of retirement (retiring at 60, 65, 70 gives a peak at 60, 65, 70); only when the public-pension replacement rate is as high as 0.7 does it move forward to ages 46-50 (gamma=1, equity 5%, retiring at 65 and at 70; retiring at 60 still peaks at 60); with high risk aversion and high returns it is even as late as 67-79. The reason is that in the model income stops at the retirement age and the retirement age is fixed, so the peak is tied to the retirement date, whereas the author's simulation may allow continued work after the peak while spending more than one earns, reducing hours, or retiring early; this is a model with a fixed retirement age. Labor supply and free time are added below and the test is redone.
- **The direction of the spending order agrees:** median consumption falls with age after 55 (about 1.03/0.86/0.31 at ages 55/65/85 for gamma=1 and 5%), in the same direction as "spend more in the 50s than in the 60s"; the consumption peak falling in ages 45-60 happens only for gamma=1 and equity 5% (about ages 51-58); for gamma=4 it is at 38-64, and at equity 12.77% it is delayed to after 65 (mostly 70 and over).
- **The survival-threshold formula:** the book's "survival threshold = 0.7 × annual living cost × remaining years" has no direct counterpart; but in the model the retirement annuity of 0.30 is already above the minimum living consumption of 0.25, so the survival threshold is about 0, which is consistent with the mechanism in Section 3.10 that "the bottom is at the minimum living consumption".

**Re-test after adding labor supply (programs die\_with\_zero\_labor.py, labor\_supply.py, output run\_labor\_output.txt).** Each year one may choose full-time (income 1.0), part-time (income 0.5, assumption) or retired, moving only toward retirement, with choice from age 40, compulsory retirement at 70, and a retirement pension of 0.30 from 65. Free time is represented by a discount lam on enjoyment capacity: multiplied by (1 − lam) when full-time, (1 − lam/2) when part-time, 1 when retired; lam is an assumption, and the book stresses that time is one of three elements but gives no number. The control group is "fixed retirement at 65", with the same free-time cost lam so that welfare is comparable. Exact solve, 22-year sample, official average medical cost, a single seed; it was verified that "fixed 65 + lam=0" equals the official-average medical scenario in Section 3.7 (depletion rate 62.0%, earlier value 61.9%).

| Equity level | gamma | lam | Median retirement age (P10-P90) | Already retired / part-time at 55 | Peak of median wealth | Depletion rate | Welfare gain relative to fixed 65 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5% | 1 | 0 | 70 | 0% / 0% | age 70 | 57.1% | +2.05 |
| 5% | 1 | 0.2 | 70 | 0% / 0% | age 70 | 52.5% | +1.08 |
| 5% | 1 | 0.4 | 66 (53-70) | 15% / 36% | age 56 | 52.8% | +1.10 |
| 5% | 1 | 0.6 | 51 (44-69) | 63% / 31% | age 49 | 61.6% | +5.14 |
| 5% | 4 | 0 | 70 | 0% / 0% | age 70 | 10.1% | +6.32 |
| 5% | 4 | 0.4 | 70 (61-70) | 2% / 2% | age 70 | 7.6% | +3.79 |
| 5% | 4 | 0.6 | 67 (56-70) | 8% / 7% | age 70 | 6.4% | +3.18 |
| 12.77% | 1 | 0 | 70 | 0% / 0% | age 70 | 5.0% | +0.63 |
| 12.77% | 1 | 0.2 | 53 (46-65) | 62% / 8% | age 62 | 5.4% | +2.39 |
| 12.77% | 1 | 0.4 | 46 (42-54) | 93% / 3% | age 62 | 6.7% | +8.98 |
| 12.77% | 1 | 0.6 | 43 (40-48) | 99% / 0% | age 61 | 7.5% | +17.97 |
| 12.77% | 4 | 0.2 | 62 (52-70) | 21% / 19% | age 74 | 0.8% | +1.51 |
| 12.77% | 4 | 0.4 | 56 (48-67) | 48% / 36% | age 70 | 1.1% | +4.11 |
| 12.77% | 4 | 0.6 | 52 (45-65) | 66% / 30% | age 70 | 1.4% | +8.89 |

- **When free time has no value (lam=0), people work until the compulsory retirement age of 70, and the wealth peak is also at 70:** the work income is simply a free gain.
- **For the net-worth peak to fall in the book's ages 45-60, both a high value of free time and low risk aversion are needed:** at equity 5% and gamma=1, the wealth peak is at 56 for lam=0.4 and at 49 for lam=0.6; at gamma=4, even lam=0.6 still gives 70 (cautious people keep working and accumulating).
- **With high returns people retire very early, but the peak is not necessarily early:** at equity 12.77%, gamma=1 and lam ≥0.2 the median retirement age is 43-53, but the wealth peak is at 61-62, possibly because wealth keeps compounding after retirement (a guess).
- **The welfare gains from flexibility are all positive (+0.63 to +17.97), and the change in the depletion rate depends on the return level:** at the 5% level with lam=0.6 the depletion rate rises from 45.8% under fixed 65 to 61.6%.
- **So the book's "ages 45-60" result can be reproduced in my model only at equity 5%, gamma=1 and lam≥0.4 (in the global sensitivity it is only 15%; see 3.14), and it requires my assumed lam (the value of free time) to be high enough:** this parameter has no official data to calibrate it, so I cannot say whether the book's number holds or not, only that it depends on this unknown. The book's app has a "free time" input, which matches this point, but the formula is not public.
- **Limitations:** work income is fixed at 1.0 (no income growth), part-time income is 0.5, retirement is irreversible, the retirement pension starts at 65 regardless of whether one works, there is no unemployment or health shock; only the 22-year sample and a single seed are used.

**Rule 9 (take the greatest risks when the loss is smallest).** After reading Chapter 9 it is confirmed: the book refers to the asymmetric risk of life choices such as career, moving and starting a business (little downside and large upside when young), not to stock asset allocation. I earlier tested it as "the equity share falls with age", which was a misreading. This study does not model career or startup choices, so this rule was not tested. Supplementary note (not a rule in the book): the model's optimal equity share at gamma=1 is 100% at every age (in these 22 years stocks beat bonds by a wide margin, and the real bond return is only about 0.085%), while at gamma=4 it is 100% until about age 50 and falls to 40%-60% from 60, meaningful only for the combination of age and risk aversion.

### 3.7 Risks the book does not discuss (1): out-of-pocket medical cost

Out-of-pocket medical cost raises the depletion rate of both strategies, more for the 4% rule; the welfare gap of die-with-zero shrinks but stays positive. Equity 5%, annuity replacement rate 0.30:

| Sample | Scenario | Die-with-zero depletion rate | 4% rule depletion rate | Welfare gap |
| --- | --- | --- | --- | --- |
| 22 years | No medical | 51.4% | 19.9% | +3.50 |
| 22 years | Official average | 61.9% | 36.6% | +2.63 |
| 22 years | Add randomness (sigma=1) | 62.9% | 36.5% | +2.66 |
| 22 years | Doubled out-of-pocket | 70.4% | 52.9% | +2.13 |
| 54 years | No medical | 62.4% | 31.6% | +3.12 |
| 54 years | Official average | 69.6% | 46.4% | +2.20 |
| 54 years | Add randomness | 70.9% | 46.1% | +2.24 |
| 54 years | Doubled out-of-pocket | 77.0% | 57.8% | +1.67 |

Under raw returns, the die-with-zero depletion rate with no medical cost is 1.5% (22 years) and 2.4% (54 years); after adding official average medical cost it is 5.8% and 9.1%, higher than the 4% rule's 4.7% and 7.2%, but the welfare gap is still positive and changes little (22 years +14.73 to +14.24, 54 years +16.32 to +15.81). "Doubled out-of-pocket" under raw returns gives 9.9% (22 years) and 14.8% (54 years).

**The effect of random shocks is very small.** Adding randomness in the 22-year sample makes almost no difference (61.9% vs 62.9%), because the part that cannot be paid is absorbed by the safety net. This is a result of the model setting, and it cannot be said that medical risk is unimportant. In addition, in the 54-year sample (raw returns) at annuity replacement rates 0.4 and 0.5, adding randomness differs more from the official average (3.6% vs 6.9%, 1.9% vs 5.6%), possibly related to the higher volatility of the sample; I did not verify this.

**The U shape in the annuity replacement rate remains, with the bottom moving right.** With no medical cost the bottom is at 0.25; with official average medical cost it is near 0.4 (22 years, an earlier version of the output; the rerun of the new version gives 0.3→61.9%, 0.5→56.5%: 0.3→62.0%, 0.4→49.3%, 0.5→56.6%, 0.6→62.5%; 54 years, shifted to 5%: 0.4→61.4%). This is consistent with the mechanism in 3.10: the annuity must cover both the minimum living consumption and medical cost. I only measured the movement of the bottom and did not run a separate causal experiment of cmin plus medical cost. In the 54-year sample with random shocks added, 0.3-0.5 is almost flat (70.9%, 70.6%, 67.5%), and the bottom is no longer clear; under raw returns the depletion rate falls monotonically with the replacement rate. These use only 2 seeds.

**The change in the annuitization share is not monotonic.**

| Sample | Scenario | γ1 | γ2 | γ4 | γ2, floor 1.0 |
| --- | --- | --- | --- | --- | --- |
| 22 years | No medical | 2% | 31% | 68% | 57% |
| 22 years | Official average | 1% | 31% | 79% | 59% |
| 22 years | Add randomness | 1% | 29% | 73% | 57% |
| 22 years | Doubled out-of-pocket | 0% | 17% | 67% | 46% |
| 54 years | No medical | 31% | 72% | 85% | 90% |
| 54 years | Official average | 13% | 76% | 90% | 93% |
| 54 years | Add randomness | 12% | 69% | 83% | 91% |
| 54 years | Doubled out-of-pocket | 3% | 51% | 86% | 89% |

Main changes: in the 22-year sample, gamma=4 rises from 68% to 79% (official average), gamma=1 is about 0% to 2%, gamma=2 is unchanged (31%); with doubled out-of-pocket, gamma=2 falls to 17%. The direction is not monotonic, and I did not verify the cause; it may be that the illiquidity of the annuity and its insurance value against medical shocks offset each other.

### 3.8 Risks the book does not discuss (2): LTC disability

LTC disability is added on top of out-of-pocket medical cost (official average). The disability rate is calibrated to 16.47% at 65 and over, which implies disability rates at 65-74, 75-84 and 85 and over of about 4.8%, 19.4% and 39.3% (the age distribution is my assumption), an average of about 3 disability years, and 37.5% of people becoming disabled after retirement.

**The effect on the depletion rate is smaller than expected, but this does not necessarily mean the risk is small.** At equity 5%, the die-with-zero depletion rate rises by only another 1.1 to 5 percentage points; the share of disabled years in which cash on hand after paying medical and care costs is insufficient for the minimum living consumption is as high as 79%-93% at the 5% level; in the model this part is absorbed by the safety net or family, and the depletion rate does not reflect this shortfall, so the depletion rate understates the true financial shock of LTC; the shortfall is quantified in Section 3.15.

| Sample | Equity level | Scenario | Die-with-zero depletion rate | 4% rule depletion rate | Welfare gap | Disabled years with cash insufficient for minimum living |
| --- | --- | --- | --- | --- | --- | --- |
| 22 years | 5% | No LTC | 61.9% | 36.6% | +2.62 | — |
| 22 years | 5% | Official out-of-pocket | 63.6% | 35.8% | +2.66 | 79.3% |
| 22 years | 5% | Full cost of hired caregiver | 64.9% | 38.1% | +2.67 | 84.6% |
| 22 years | 5% | Full cost + halved enjoyment | 66.9% | 38.1% | +2.74 | 86.5% |
| 22 years | Raw | No LTC | 5.6% | 4.6% | +14.26 | — |
| 22 years | Raw | Official out-of-pocket | 9.2% | 4.4% | +14.14 | 9.6% |
| 22 years | Raw | Full cost of hired caregiver | 11.0% | 5.1% | +14.11 | 13.2% |
| 22 years | Raw | Full cost + halved enjoyment | 13.8% | 5.1% | +13.90 | 15.8% |
| 54 years | 5% | No LTC | 70.2% | 46.4% | +2.21 | — |
| 54 years | 5% | Official out-of-pocket | 71.3% | 45.7% | +2.26 | 88.1% |
| 54 years | 5% | Full cost of hired caregiver | 72.1% | 47.1% | +2.26 | 91.7% |
| 54 years | 5% | Full cost + halved enjoyment | 73.1% | 47.1% | +2.35 | 92.6% |
| 54 years | Raw | No LTC | 9.1% | 6.7% | +15.94 | — |
| 54 years | Raw | Official out-of-pocket | 12.3% | 6.4% | +15.89 | 14.2% |
| 54 years | Raw | Full cost of hired caregiver | 14.2% | 6.8% | +15.86 | 18.4% |
| 54 years | Raw | Full cost + halved enjoyment | 17.0% | 6.8% | +15.79 | 21.2% |

The welfare gap of die-with-zero is positive in all scenarios (+2.21 to +2.74 at the 5% level, +13.90 to +15.94 under raw returns).

**The change in the annuitization share is the most pronounced.**

| Sample | Scenario | γ1 | γ2 | γ4 | γ2, floor 1.0 |
| --- | --- | --- | --- | --- | --- |
| 22 years | No LTC | 1% | 31% | 79% | 59% |
| 22 years | Official out-of-pocket | 1% | 26% | 80% | 56% |
| 22 years | Full cost of hired caregiver | 0% | 17% | 73% | 46% |
| 22 years | Full cost + halved enjoyment | 0% | 16% | 72% | 47% |
| 54 years | No LTC | 13% | 76% | 90% | 93% |
| 54 years | Official out-of-pocket | 9% | 71% | 94% | 94% |
| 54 years | Full cost of hired caregiver | 4% | 52% | 92% | 91% |
| 54 years | Full cost + halved enjoyment | 3% | 56% | 90% | 90% |

At gamma=2 the annuitization share falls (22 years from 31% to 16%-26%, 54 years from 76% to 52%-71%), and falls more for full cost of hired caregiver than for official out-of-pocket; at gamma=4, in the 22-year sample it is almost unchanged under official out-of-pocket (79% vs 80%) and falls by 6 to 7 percentage points in the hired-caregiver scenarios, while in the 54-year sample it rises by 0 to 4 points. The U shape in the annuity replacement rate remains: at the 5% level the bottom is at 0.4-0.5 (22 years official out-of-pocket 0.4→55.0%, 0.5→54.5%, the other scenarios at 0.4), and under raw returns the depletion rate falls monotonically with the replacement rate.

The depletion rate of the 4% rule in the 22-year sample is almost unchanged, even slightly lower (36.6% to 35.8%), which is related to the amplified mortality hazard of the disabled; see 3.9.

### 3.9 Sensitivity of the LTC assumption: mortality hazard of the disabled

The multiple on the disabled's mortality hazard is my assumption, and 1, 2 (baseline) and 3 times are tested. Each multiple recalibrates the disability onset probability (h0 = 0.0067, 0.0095, 0.0121) so that the average disability rate at 65 and over is still 16.47%. The higher the multiple, the higher the share ever disabled (29.9%, 37.5%, 43.2%) and the shorter the average disability years (3.19, 2.98, 2.83 years).

**The gamma=2 annuitization share rises with the multiple (for gamma=4 in the 54-year sample it is 94%, 94%, 93%, basically flat; equity 5%, annuity floors 0.3 and 1.0; fair price computed from cohort survival):**

| Sample | Scenario | Multiple | γ2 | γ4 | γ2, floor 1.0 |
| --- | --- | --- | --- | --- | --- |
| 22 years | No LTC | — | 31% | 79% | 59% |
| 22 years | Official out-of-pocket | 1 | 22% | 79% | 52% |
| 22 years | Official out-of-pocket | 2 | 26% | 80% | 56% |
| 22 years | Official out-of-pocket | 3 | 29% | 82% | 61% |
| 22 years | Full cost of hired caregiver | 1 | 14% | 70% | 44% |
| 22 years | Full cost of hired caregiver | 2 | 17% | 73% | 46% |
| 22 years | Full cost of hired caregiver | 3 | 20% | 73% | 49% |
| 54 years | No LTC | — | 76% | 90% | 93% |
| 54 years | Official out-of-pocket | 1 | 65% | 94% | 95% |
| 54 years | Official out-of-pocket | 2 | 71% | 94% | 94% |
| 54 years | Official out-of-pocket | 3 | 73% | 93% | 95% |
| 54 years | Full cost of hired caregiver | 1 | 47% | 92% | 91% |
| 54 years | Full cost of hired caregiver | 2 | 52% | 92% | 91% |
| 54 years | Full cost of hired caregiver | 3 | 54% | 92% | 92% |

**Depletion rates of die-with-zero and the 4% rule (equity 5%, official out-of-pocket):**

| Sample | Multiple | Die-with-zero depletion rate | 4% rule depletion rate | Welfare gap |
| --- | --- | --- | --- | --- |
| 22 years | No LTC | 61.9% | 36.6% | +2.62 |
| 22 years | 1 | 63.8% | 39.0% | +2.62 |
| 22 years | 2 | 63.6% | 35.8% | +2.66 |
| 22 years | 3 | 63.3% | 32.9% | +2.71 |
| 54 years | No LTC | 70.2% | 46.4% | +2.21 |
| 54 years | 1 | 71.4% | 47.8% | +2.21 |
| 54 years | 2 | 71.3% | 45.7% | +2.26 |
| 54 years | 3 | 71.0% | 43.5% | +2.30 |

**Reading**

- The annuitization share rises as the multiple rises (gamma=2, official out-of-pocket, 22 years 22%, 26%, 29%; 54 years 65%, 71%, 73%). This is the opposite of the intuition that "the disabled have a high mortality hazard, so the annuity is worth less to them"; the reason is that the fair price is computed from the actual survival of the cohort, and the earlier the disabled die, the cheaper the annuity is for everyone. The earlier "monotonic fall" (when the price used healthy-person mortality and was overstated by about 6.5%) was an artifact of a pricing error; see 3.19. Whatever the multiple, the gamma=2 annuitization share falls relative to no LTC (at multiple 1, 31% falls to 22% and 76% to 65%; the 54-year sample at gamma=4 does not fall, 94% under official out-of-pocket against 90% with no LTC), so the main cause is not the mortality hazard; I did not verify the cause, and it may be that care costs require cash (the larger fall under full cost of hired caregiver supports this).
- The depletion rate of the 4% rule falls as the multiple rises (for example 22 years 39.0% to 32.9%), higher than no LTC (36.6%) at multiple 1 and lower than no LTC at multiples 2 and 3. This is because the depletion rate counts only survivors, and the earlier the disabled die, the earlier they leave the calculation; it cannot be read as the 4% rule being better able to withstand LTC. The die-with-zero DP depletion rate is almost unaffected by the multiple (63.8%, 63.6%, 63.3%).
- gamma=4 changes very little over multiples 1 to 3 (22 years official out-of-pocket 79%-82%, hired caregiver 70%-73%, 79% with no LTC; 54 years 92%-94%, 90% with no LTC), higher than no LTC in the 54-year sample.
- The welfare gap of die-with-zero is still positive and changes very little at all multiples, so the conclusion is unaffected.

**Limitations:** only the mortality-hazard multiple is tested; the growth rate of the disability rate with age and other levels of the enjoyment discount are not. The depletion rates and welfare gaps use only 2 simulation seeds.

### 3.10 Supplement: the U shape of depletion rate against annuity replacement rate

The relationship between the annuity replacement rate and the depletion rate of the die-with-zero strategy is U-shaped, with the bottom at the minimum living consumption cmin (baseline 0.25), not at 0.3 as I first thought.

| Replacement rate | Depletion rate | Depleted before 75 | Depleted before 85 | Median wealth at 65 | Forced to the minimum consumption when depleted |
| --- | --- | --- | --- | --- | --- |
| 0.10 | 70.0% | 41.6% | 67.1% | 5.79 | 100% |
| 0.20 | 60.8% | 16.4% | 53.9% | 5.76 | 100% |
| 0.25 | 47.6% | 1.1% | 30.4% | 5.61 | 0% |
| 0.30 | 51.3% | 2.0% | 36.9% | 5.06 | 0% |
| 0.40 | 57.6% | 5.0% | 49.2% | 4.12 | 0% |
| 0.50 | 62.9% | 11.2% | 58.5% | 3.27 | 0% |
| 0.70 | 71.6% | 37.7% | 70.5% | 1.85 | 0% |

- **Left half (replacement rate below cmin):** the annuity cannot cover the minimum living level, 100% of the depleted are forced down to the floor, and depletion comes earlier; this is a real risk.
- **Right half (replacement rate above cmin):** the annuity already covers the minimum living level, the consumption of the depleted is all above the floor, and the die-with-zero strategy knows the annuity will hold up after savings are used up, so it uses savings faster. This is "spending down on purpose" and cannot be read as a worse retirement.
- **Causal check:** changing only cmin moves the bottom with it. With cmin=0.15, 0.25, 0.35 the lowest depletion rates are at replacement rates 0.15 (38.1%), 0.25 (47.6%) and 0.35 (54.9%), and the right-half curves of the three overlap (0.5 is 62.9% in all). This set uses a single simulation seed.
- At equity 12.77% the same shape remains but is shallow: depletion rates at replacement rates 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.7 are 7.6%, 3.7%, 1.2%, 1.5%, 2.0%, 2.5%, 3.5%.
- The low-consumption share of 0.0% at annuity replacement rate 0.5 is mechanical, because low consumption is defined as below 0.5. The depletion rate is not welfare; to judge which replacement rate is better, look at welfare and the low-consumption share.

### 3.11 Robustness: solution method

Results solved with sampled scenarios are unstable, and increasing the number of scenarios does not approach the exact solution monotonically from one direction; the noise disappears only with the exact solve that weights all historical years equally. 1500 scenarios are already close to the exact solution (within about 1 percentage point). The depletion rates and welfare gaps in the 1500-scenario row of the table below are taken from run\_convergence\_output.txt with 3 seeds, and the annuitization shares from run\_multiseed\_nS1500\_fixalpha.txt with 5 seeds, so the number of seeds differs.

| Solution method | Die-with-zero depletion rate (equity 5%, replacement rate 0.3) | Annuitization share, gamma=2, floor 0.3 | Annuitization share, gamma=1, floor 1.0 |
| --- | --- | --- | --- |
| 120 scenarios | 58.1% ± 9.9% | 41% | 34% |
| 500 scenarios | 46.6% ± 4.2% | 21% | 6% |
| 1500 scenarios | 50.8% ± 1.4% | 30% | 17% |
| Exact solve | 51.3% ± 0.3% | 31% | 17% |

Number of seeds: 5 for 120 and 500 scenarios, 3 for 1500, 5 for the exact solve. 120 scenarios are biased high and 500 low, deviating in opposite directions. The convergence criterion set beforehand (the mean difference between 1500 and 500 scenarios being smaller than half the between-seed standard deviation at 500) was not met: the mean differences in depletion rate at replacement rates 0.2, 0.3, 0.5 are +5.0, +6.2, +7.3 percentage points. My own explanation: the historical sample has only 22 return points, so sampling from it has sampling error that does not vanish monotonically as N grows; 1500 being close to the exact solution supports this, but it is not a strict proof. The numbers in all other sections of this chapter are exact solves.

### 3.12 Robustness: length of the historical sample

Extending the sample to 54 years did not lower equity returns; the arithmetic mean is instead 17.9% and the standard deviation 40.5%; the high return comes mainly from the 1987-1989 bubble (excluding these 3 years the arithmetic mean falls from 17.9% to 12.5%), and the high volatility also includes the extreme years 1972-1974 (after excluding 1987-1989 the standard deviation is still about 34%); the worst year is 1974 (equity about −71%, safe asset about −25%). With the dividend yield assumed at 1%, 2%, 4%, the 54-year real equity mean is 16.2%, 16.8%, 17.9%, a small effect.

| Sample | Real equity arithmetic mean | Geometric mean | Standard deviation | Safe-asset mean |
| --- | --- | --- | --- | --- |
| 22 years (2004-2025) | 12.77% | 10.00% | 24.87% | 0.085% |
| 31 years (1995-2025) | 10.57% | 7.29% | 26.27% | 1.37% |
| 54 years (1972-2025) | 17.93% | 10.87% | 40.48% | 1.62% |

| Item | 22 years | 31 years | 54 years |
| --- | --- | --- | --- |
| Shifted to 5%: die-with-zero depletion rate | 51.4% | 53.3% | 62.4% |
| Shifted to 5%: 4% rule depletion rate | 19.9% | 18.4% | 31.6% |
| Raw returns: die-with-zero depletion rate | 1.5% | 8.5% | 2.4% |
| Raw returns: 4% rule depletion rate | 2.6% | 4.9% | 5.5% |
| Depletion rate at annuity replacement rate 0.2 / 0.3 / 0.5 (5%) | 61.0 / 51.4 / 63.2% | 62.5 / 53.3 / 64.9% | 69.9 / 62.4 / 72.9% |
| Depletion rate at annuity replacement rate 0.2 / 0.3 / 0.5 (raw) | 3.6 / 1.5 / 2.4% | 14.8 / 8.5 / 12.4% | 7.1 / 2.4 / 2.8% |
| Annuitization share (5%, gamma 1 / 2 / 4, floor 0.3) | 2 / 31 / 68% | 19 / 59 / 81% | 31 / 72 / 85% |
| Annuitization share (raw, gamma 1 / 2 / 4, floor 0.3) | 1 / 4 / 29% | 3 / 19 / 54% | 12 / 26 / 56% |

The directions all hold: when shifted to 5% the die-with-zero depletion rate is higher than that of the 4% rule; the depletion rate against the annuity replacement rate is U-shaped; the annuitization share rises with gamma. The largest effect is still the equity return level, not the sample length: with 22-year raw returns the gamma=2 annuitization share is only 4%, and shifted to 5% it is 31%. Under raw returns die-with-zero no longer always has a higher depletion rate than the 4% rule (lower in the 22- and 54-year samples, higher in the 31-year one).

One limitation to note here: shifting to 5% shifts the arithmetic mean, and the 54-year sample has a standard deviation as high as 40%, so its geometric return after the shift is far below that of the 22-year 5% group; the two therefore cannot be compared as the same return level, and part of the higher 54-year depletion rate comes from this.

### 3.13 Numerical validation

This section checks whether the solver itself computes correctly; it does not check the model's assumptions. Setting: exact solve, 22-year sample, official average medical cost, equity shifted to 5% (programs num\_validation.py, num\_validation\_D.py).

**A. Grid convergence.** Refining the wealth grid from 160 to 320 and 640 points, the consumption grid from 60 to 120, and the wealth cap from 80 to 160, the die-with-zero depletion rate changes by at most 0.06 percentage points (61.85%-61.91%), the welfare gap stays at +2.630 to +2.635, and median wealth at 65 is 5.309 to 5.335. The criterion I set beforehand was a depletion-rate change below 0.3 percentage points; passed.

**B. Comparison with the Merton analytic solution (gamma=2, no income, no mortality, no medical cost).** This one only partly passes. The relative difference of the consumption-to-wealth ratio from the analytic solution at ages 51, 54, 57 is -2.6%, -1.6%, -0.6%, short of the 1% criterion set beforehand, and larger when young. The optimal equity share is 0.85 from the DP and 0.96 analytically; I think this comes mainly from the solver using only 3,000 return draws per period (the analytic value uses 2 million), not from a formula error; in Section 3.20, after increasing the draws to 20,000, the equity-share gap disappears (0.950-0.970 vs 0.96); the consumption-to-wealth gap was not measured again. The exact solve with historical returns (all historical years equally weighted) is unaffected by this sampling error.

**C. Stability across seeds (20 simulation seeds, paired).**

| Metric | Mean | 95% confidence interval |
| --- | --- | --- |
| Die-with-zero depletion rate | 61.74% | 61.60%-61.89% |
| 4% rule depletion rate | 36.68% | 36.56%-36.80% |
| Depletion-rate gap (die-with-zero minus 4% rule) | +25.06 percentage points | +24.94 to +25.19 |
| Welfare gap (die-with-zero minus 4% rule) | +2.618 | +2.610 to +2.626 |

This interval reflects only the noise of the simulated paths and does not include the uncertainty of the historical sample.

**D. Solve/simulate consistency (medical shock sigma=1).** Increasing the Gauss-Hermite points for the medical shock from 5 to 7 and 9 (3 simulation seeds; run\_num\_validation\_D\_output.txt prevails, and the D section inside run\_num\_validation\_output.txt is an earlier, wrong output) raises the depletion rate by 0.20 and 0.24 percentage points respectively; simulating with continuous lognormal or discrete points differs by less than 0.06 percentage points.

**E. Regression check.** The depletion rate with official average medical cost reproduces 61.97% (old result 61.97%), and with no medical cost it is 51.26% (old result about 51.4%); the added features did not change the old results.

**Limitations:** these checks show that the solver is numerically stable, not that the model is close to reality; the branch models (labor supply, LTC, early giving to children, time buckets) did not each get a grid-convergence check.

### 3.14 Global sensitivity: over how wide a parameter range do the conclusions hold

The sections above all compare at single parameter points. This section draws 150 Latin hypercube samples of the uncalibrated parameters at once within assumed ranges (22-year sample, official average medical cost times a multiplier, exact solve, one simulation seed per draw), and counts the share in which each conclusion holds. The ranges are my assumptions, not estimates, so the shares mean "within this assumed range", not real-world probabilities.

Parameter ranges: gamma 1-4; real equity return 3%-9%; annuity replacement rate 0.2-0.6; minimum living consumption 0.15-0.35; late-life enjoyment floor 0.3-1.0; memory dividend 0-1; out-of-pocket multiplier 0.5-2; free-time discount lam 0-0.6; altruism weight b 0.3-1.0; child youth bonus 0-2.

| Conclusion | Share in which it holds | Main parameters it depends on |
| --- | --- | --- |
| C1 Die-with-zero lifetime welfare is higher than the 4% rule (internal consistency of the model) | 100% (150/150) | None; holds in all draws |
| C3 Annuitization share at 65 exceeds 30% with a fairly priced annuity | 63% (95/150) | gamma (low, middle, high tercile 16%, 78%, 96%), equity return (76%, 64%, 50%) |
| C2 Die-with-zero depletion rate is higher than the 4% rule | 22% (33/150) | gamma (low 54%, middle 8%, high 4%), minimum living consumption (16%, 12%, 38%) |
| C5 More than 50% give early | 31% (46/150) | equity return, altruism weight b, child youth bonus |
| C4 Under flexible retirement the median wealth peak is at ages 45-60 | 15% (23/150) | lam (low 0%, middle 4%, high 42%), gamma (low 34%, middle 12%, high 0%) |

Other summaries: welfare gap minimum +1.34, median +4.49, maximum +53.17; depletion-rate gap (die-with-zero minus 4% rule) minimum -47.6 percentage points, median -13.5, maximum +32.6; median annuitization share 44%; median age of the wealth peak 70.

**This changes the earlier statement.** The single-point result above (gamma=1, equity 5%) has a die-with-zero depletion rate far above the 4% rule, but across the whole assumed range only 22% of draws are like this, and the median is actually a lower die-with-zero depletion rate. This single-point conclusion comes mainly from low gamma and high minimum living consumption and cannot be taken as a general conclusion. Only "die-with-zero lifetime welfare is higher" holds in all draws, but it is measured with the die-with-zero strategy's own utility function, and the 4% rule was never designed for this objective, so the comparison is unfair to the 4% rule.

**C1 restated: against the benchmark optimized under the same utility (sens\_global\_ce.py).** C1 in the table above is internal consistency of the model: the die-with-zero strategy is the optimum under this utility function and no rule can beat it, so holding in all 150 draws carries no information. Using the same 150 draws, we instead compare the factor (1+CE) by which the benchmark's annual consumption must be multiplied to catch up with die-with-zero's lifetime utility (CE, the equivalent-annual-consumption gap), where the benchmark is the best fixed rule found by grid search within that draw (withdrawal rate 3%, 4%, 6%, 8%, equity 60% or 100%) and the best amortization rule (equity 40%-100%).

| Benchmark | CE median | CE minimum | CE maximum | CE ≥1% | CE ≥3% | CE ≥5% |
| --- | --- | --- | --- | --- | --- | --- |
| 4% rule | +8.3% | +2.9% | +35.6% | 100% | 99% | 87% |
| Best fixed rule | +6.9% | +2.9% | +29.5% | 100% | 99% | 75% |
| Best amortization rule | +5.2% | +2.1% | +24.6% | 100% | 94% | 54% |
| The stronger of the two optimized benchmarks | +5.2% | — | — | 100% | 94% | 52% |

Reading: against a benchmark optimized under the same utility, the lifetime-utility advantage of die-with-zero is positive in all 150 assumed parameter draws, with a median of about 5.2% of annual consumption, and against the stronger benchmark 94% of draws are at least 3% and 52% at least 5%. The size grows mainly with higher equity returns (Spearman +0.63; medians of +3.7%, +4.8%, +6.6% for the low, middle and high equity-return terciles), and next with the annuity replacement rate (-0.29; the higher the public pension, the smaller). So the correct way to say it is: under die-with-zero's own utility function it is better by a median of about 5.2% in equivalent annual consumption, rather than a hard-to-interpret number such as "welfare gap +1.34 to +4.49"; this advantage is still measured by the model's enjoyment weights and is not real wellbeing. Limitations: the benchmark searches only a finite grid, and a better benchmark may exist (so CE is biased high); one simulation seed; neither optimized benchmark includes annuitization.

**Grading by degree of dependence (how the conclusions of this study are labeled):**

| Tier | Conclusion | Basis |
| --- | --- | --- |
| Robust | Die-with-zero is better in equivalent annual consumption than the optimized benchmark (the original "welfare higher than the 4% rule" is internal consistency of the model) | 150/150 |
| Conditional | A high annuitization share; a higher die-with-zero depletion rate | Depends on gamma and the minimum living consumption; shares 63%, 22% |
| Conditional, needs more extreme parameters | A net-worth peak at ages 45-60; early giving to children | Needs high lam and low gamma; needs high b, high equity returns and a youth bonus; shares 15%, 31% |

Limitations: the global sensitivity was rerun with 3 simulation seeds (the shares in which the conclusions hold are almost unchanged, with the sampling points and ranges fixed); the shares change with the ranges I set; this section did not test medical shock sigma, LTC or the length of the historical sample.

### 3.15 Shortfall metric: unable to pay even minimum living after medical costs

The depletion rate above cannot see what happens "after wealth is used up": the model lets people whose cash on hand is insufficient still consume cmin, and the missing part is silently absorbed by the safety net or family. This section measures it: shortfall = max(cmin − (wealth + this year's income + annuity − medical − care), 0), summed year by year (undiscounted), in multiples of annual income (program gap\_metric.py). Exact solve, die-with-zero policy, annuity replacement rate 0.30.


Equity shifted to 5%:

| Scenario | 22 years: share with a shortfall | 22 years: average shortfall / P90 of all | 54 years: share with a shortfall | 54 years: average shortfall / P90 of all |
| --- | --- | --- | --- | --- |
| No medical | 0.0% | 0.00 / 0.00 | 0.0% | 0.00 / 0.00 |
| Official average medical | 62.0% | 0.56 / 1.63 | 69.9% | 0.68 / 1.79 |
| Official medical + sigma 1 | 61.9% | 0.65 / 1.86 | 69.9% | 0.79 / 2.08 |
| LTC (official out-of-pocket) | 63.6% | 0.87 / 2.44 | 71.2% | 1.01 / 2.66 |
| LTC (full cost of hired caregiver) | 64.9% | 1.34 / 4.08 | 72.1% | 1.50 / 4.40 |

Note: the average shortfall is the average over everyone; the P90 column is the 90th percentile over everyone (program output). Under raw returns the results are much smaller: in the 22-year sample the share with a shortfall is 5.8% (official medical) to 11.3% (LTC, full cost of hired caregiver), in the 54-year sample 9.5% to 14.5%, and the average shortfall is 0.03 to 0.26 times annual income.

**Reading:** with no medical cost the model result is no shortfall (I did not break down the reason); after adding medical cost, at equity 5% about 62% to 72% of people cannot afford the minimum living in some years. The share of surviving years with a shortfall is 10% to 18%, and the shortfall continues after depletion. Once the shortfall is computed, the average shortfall for LTC with full cost of hired caregiver is 2.4 times that of official medical cost (22 years); this is the real financial shock that the depletion rate above does not reflect. The shortfall figures are not discounted and are in multiples of annual income, not amounts of money; they also represent only the medical and care distributions assumed in the model.

### 3.16 Cross-country long-run returns and the age structure of disability

**Cross-country returns.** The Taiwan 22-year and 54-year samples are too short, so this section uses the [Jorda-Schularick-Taylor Macrohistory Database R6](https://www.macrohistory.net/database/) (18 countries, about 150 years) to check how sensitive the conclusions are to the return distribution. Real return = (1+nominal total return)/(1+inflation)-1; equities use eq\_tr and bonds bond\_tr (including price changes, unlike the "coupon only" Taiwan bonds above). Exact solve, other settings as in 3.1 (gamma=1, official average medical cost switched off, annuity replacement rate 0.30), and the annuitization share is computed at gamma=2. Program jst\_returns.py.

| Sample | Real equity return (arithmetic / geometric) | Raw: die-with-zero depletion / 4% rule / welfare gap | Shifted to 5%: die-with-zero depletion / 4% rule / welfare gap | gamma=2 annuitization (raw / 5%) |
| --- | --- | --- | --- | --- |
| US 1900-2020 | 8.5% / 6.7% | 10.7% / 4.3% / +7.27 | 44.6% / 12.2% / +3.16 | 20% / 65% |
| UK 1900-2020 | 6.6% / 4.9% | 25.7% / 10.1% / +4.90 | 44.3% / 14.7% / +3.35 | 41% / 61% |
| Japan 1900-2020 | 7.7% / 4.0% | 27.9% / 16.3% / +5.82 | 53.2% / 22.6% / +3.47 | 36% / 54% |
| Germany 1950-2020 | 11.4% / 8.4% | 4.5% / 1.8% / +10.29 | 46.7% / 14.0% / +2.70 | 35% / 86% |
| 17 countries 1950-2020 (300 country-years drawn) | 8.7% / 5.7% | 17.5% / 7.5% / +6.36 | 50.0% / 16.6% / +2.82 | 54% / 83% |
| 17 countries 1900-2020 (300 country-years drawn) | 6.2% / 2.7% | 41.0% / 18.3% / +4.18 | 52.7% / 21.5% / +3.35 | 53% / 60% |

**Reading.** In these cross-country samples the welfare gap of die-with-zero is always positive and the depletion rate is always above that of the 4% rule (gamma=1), consistent in direction with the Taiwan samples. The size of the depletion rate varies mainly with the equity return level: with historical returns, Germany after 1950 (arithmetic 11.4%) has only 4.5% and the UK (6.6%) has 25.7%; after shifting to 5% all countries are at 44%-53%. The gamma=2 annuitization share also varies greatly with the return level (raw 20%-54%, after the shift 54%-86%), so the more stable conclusion is the direction, not the numbers. The return of the raw Taiwan 22-year sample (12.77%) is at the high end of these samples, and its depletion rate of 1.5% is lower than the raw depletion rate of every JST sample (lowest 4.5%).

**Limitations.** The model assumes returns are independent year to year (iid); here only the return distribution is changed, no block bootstrap was done, and serial correlation of returns is not handled; to save computation the pooled samples draw only 300 country-years (a single draw), and include extreme years such as the two world wars; bond total returns are very negative in periods of severe inflation. Cross-country returns are not a forecast of Taiwan's future returns.

**Age structure of disability.** The model's disability rate is calibrated only to the overall 16.47% at 65 and over; here it is checked against age-specific survey figures: the ROC year 102 (2013) National Health Interview Survey (self-reported difficulty with any ADL) gives 7.0% at 65-74, 21.6% at 75-84 and 44.2% at 85 and over (overall 15.7%); the 2010 National Long-Term Care Needs Survey gives 7.29% to 48.59%. The corresponding values of the model's current growth rate of 8% (h0=0.0095) are 4.8%, 19.4%, 39.3%; a growth rate of 10% gives 4.1%, 18.5%, 43.2%. Both estimate the oldest age group closely but underestimate 65-74 (survey 7.0%), so the current setting is roughly reasonable but does not match the age distribution exactly (program ltc\_age\_check.py). The definitions of disability in the two surveys are also not necessarily the same as that of the 16.47%.

**Data not found.** Actual quotes for immediate annuities: Fubon's Xin An e-Sheng immediate annuity has an upper issue age of 64, with no public payout illustration for 65, so the annuity price (fair price plus loading) remains an assumption. Inverse calibration (backing out gamma from the actual distribution of household assets) was not done either.

### 3.17 Housing as late-life liquidity (illustrative)

The model originally had no housing. This section adds the simplest version: at the start of age house\_age, net housing equity H (multiple of annual income) is converted into cash all at once, representing downsizing or a reverse mortgage, and included in both the solve and the simulation. Setting: exact solve, 22-year sample, equity shifted to 5%, official average medical cost, gamma=1, looking only at the die-with-zero policy (program housing\_test.py). **H and the conversion age are both assumptions; I did not find official statistics on net housing equity by age in Taiwan.**

| Housing H (multiple of annual income) | Conversion age | Depletion rate | Average shortfall | Median consumption at 85 |
| --- | --- | --- | --- | --- |
| 0 (baseline) | — | 61.9% | 0.56 | 0.25 |
| 3 | 65 / 75 / 85 | 59.2% / 56.1% / 60.6% | 0.52 / 0.43 / 0.37 | 0.25 / 0.25 / 0.85 |
| 6 | 65 / 75 / 85 | 56.5% / 50.3% / 59.5% | 0.49 / 0.33 / 0.30 | 0.25 / 0.55 / 1.25 |
| 10 | 65 / 75 / 85 | 51.8% / 44.4% / 58.7% | 0.43 / 0.25 / 0.26 | 0.25 / 0.71 / 1.93 |

**Reading.** Converting housing to cash reduces the shortfall and raises late-life consumption; the later the conversion, the smaller the shortfall roughly (at H=10 the average shortfall of 0.26 for conversion at 85 is slightly above the 0.25 for 75) and the higher the late-life consumption, but with conversion at 85 the depletion rate hardly falls, because the depletion rate is defined as wealth at the start of any year after retirement being below 0.05, which was already counted before the conversion. The shortfall and consumption at 85 are the more suitable comparison metrics. This version treats housing as one-off cash, without the utility of living there, rent, house-price volatility, transaction costs or repayments, and the 4% rule was not treated the same way.

**Spouse.** A spouse (joint survival, survivor annuity, economies of scale in household size) requires changing the state space; I did not do it, and all results above are for a single person.

### 3.18 Using data to replace assumptions: what was and was not found

This section looks item by item for data to replace the assumed values above. First, a note on the quality of evidence: most numbers in the table below come from news, blogs or web compilations; I did not read the original tables and they can serve only as orders of magnitude; one fetch of the original DGBAS and MOHW PDFs failed (connection refused), and another round of subagents read only the table-of-contents page.

| Assumption | Data found | Meaning for the model |
| --- | --- | --- |
| Net housing equity H (3, 6, 10 times annual income used in the demonstration) | DGBAS household wealth distribution: in 2021 average household wealth NT$16.38 million, median NT$8.94 million; real estate is about 30% of household-sector net worth (29.96% at the end of 2024, 32.11% at the end of 2022; secondary compilation). Wealth or housing by age of the household head: **not found** | Average real estate of all households about NT$4.9 million (my rough estimate from 16.38 million times 30%), about 6.4 times the model's working-life annual income of NT$760,632, which falls within the 6-10 times of the demonstration; but there is no direct figure for households aged 65 and over, and nearly half of elderly households fall in the lowest income group, so 10 times may be overstated |
| Cost of a hired foreign caregiver (current 0.331 times annual income) | Web compilation: hiring a foreign home caregiver costs about NT$20,906 to 26,152 a month (including statutory expenses, excluding meals), corresponding to 0.33 to 0.41 times annual income; average monthly fee of residential institutions: **not found** (only found that from 2026 the residential-service subsidy is at most NT$15,000 per person per month) | The current 0.331 is the low end of the range. The cost was changed to 0.413 (NT$26,152 a month) and rerun; see below |
| Immediate annuity price | Fubon immediate annuity issue ages 18-64 (not applicable at 65); Taiwan Life's older "Ji Xiang Li" immediate annuity brochure example: age 70, single premium about NT$10.03 million, NT$50,000 a month (about 6.0% a year, my own conversion; whether the product is still on sale and whether it includes a guarantee period is unclear). **A current quote at 65 was not found** | There is no number usable to calibrate the loading rate; the annuity price remains an assumption, and the loading sensitivity in 3.4 must be kept |
| Age structure of disability | ROC year 102 (2013) survey 7.0%, 21.6%, 44.2% (Section 3.16); dementia prevalence at 65 and over 7.99% (ROC year 112 community survey, about 350,000 people); 2010 census disability rate 12.7% (old). Mortality of the disabled and average disability years: **not found** | The age structure is roughly reasonable; the mortality hazard multiple of the disabled (2 times) still has no data, so the sensitivity of 1, 2, 3 times is kept |
| Spouse | Ministry of the Interior statistics: the age gap between men and their spouses at marriage rises from about 0.25 years at ages 26-30 to about 6.61 years at 51 and over (ROC years 112-113); the Ministry has tables of married and widowed people aged 65 and over by sex, but I did not obtain the original values; 2022 survey of the elderly: about one third of the elderly live alone or only with a spouse, 9.11% live alone | The spouse is still not modeled; the next step for the data is to obtain the Ministry of the Interior's marital-status table and use it to compute joint survival |

**Rerun with an LTC cost of 0.413 (ltc\_cost\_check.py).** 22-year sample, equity 5%, gamma=2, fairly priced annuity, LTC calibrated to 16.47%, a single simulation seed:

| LTC cost (multiple of annual income) | gamma=2 annuitization | Depletion rate | Share with a shortfall | Average shortfall |
| --- | --- | --- | --- | --- |
| 0.160 (official out-of-pocket) | 26% | 47.0% | 32.8% | 0.42 |
| 0.331 (current hired caregiver) | 17% | 46.3% | 41.7% | 0.81 |
| 0.413 (NT$26,152 a month) | 14% | 47.4% | 44.5% | 1.01 |

When the cost goes from 0.331 to 0.413, annuitization falls from 17% to 14% and the average shortfall rises from 0.81 to 1.01, in the same direction as above. This setting (medical cost without random shocks, a single seed) differs from the table in 3.8, so the absolute numbers cannot be compared directly with 3.8.

**Conclusion.** The data found in this round support only two things: housing of 6-10 times annual income is not unreasonable in order of magnitude for all households; and a range of 0.33-0.41 for the cost of a hired caregiver. The annuity price, the mortality hazard of the disabled, housing and wealth by age, and joint survival of spouses still have no data, and these assumptions remain assumptions.

### 3.19 Committee review, follow-up tests and the annuity discount-rate fix

**Revision log.** This section records the fixes to the programs and conclusions after the committee review; the table below first lists the date, content and impact, with details in the paragraphs that follow.

| Date | Fix | Impact |
| --- | --- | --- |
| 2026-11-26 | Annuity pricing discount rate: the default 1% was wrongly used; changed to the sample mean bond return | All annuitization shares recomputed |
| 2026-11-27 | Averaging of the annuitization share: those who died before 65 were averaged in; changed to count only those alive at 65 | Annuitization shares were too low and have been recomputed |
| 2026-11-30 | Fair price of the LTC annuity: healthy-person mortality was used; changed to the actual survival of the cohort fully healthy at 65 (price factor 21.52 reduced to 20.20) | Annuitization shares in the LTC sections rise; the conclusion "annuitization falls as the disabled's mortality multiple rises" reverses (Section 3.9) |
| 2026-11-30 | Bequest utility discounted one period too few (bq\_u) | Affects only diagnostic quantities read by early\_giving.py and check\_code\_issues.py; the policy is unchanged |
| 2026-12-01 | Added configuration robustness and follow-up tests (Sections 3.20-3.22); C1 of the global sensitivity downgraded to internal consistency (Section 3.14) | The depletion-rate conclusion must be read together with the return level and the value of shortfall |
| 2026-12-06 | Added the life-cycle path, nominal-pension and tax scenarios (Section 3.23); the core model gained pension\_infl, tax\_work, tax\_pension and tax\_gain (default 0; old results are unaffected); the plots use the average of 5 seeds with nS=500 because single-seed wealth levels were biased high | New scenario results only; earlier chapters unchanged |

After writing Sections 3.1-3.18, I asked five committee members (a reality checker, a financial analyst, an investment researcher, a code reviewer and a software architect) to look for flaws in the system. They are AI agents, and their opinions are reasoning plus partial reading of the code, not review by human experts; below I list only the items I verified or reran myself.

**Confirmed bug: annuity pricing discount rate.** annuity\_factor always used Params.mu\_b (default 1%) as the discount rate, inconsistent with the bond returns of the historical sample. In the 22-year sample the mean bond return is only about 0.085%, so the annuity was treated as cheap; in the 54-year sample it is 1.62%, so the annuity was treated as expensive. After the fix (use the sample mean bond return when historical returns are given), the sections that depend on the annuitization share (3.3, 3.4, 3.7, 3.8, 3.9, 3.12, C3 of 3.14, 3.16, 3.18) have all been rerun and updated with the fixed program. Equity 5%, fairly priced annuity, late-life enjoyment floor 0.3:

| Sample | gamma 1 / 2 / 4 before the fix | gamma 1 / 2 / 4 after the fix |
| --- | --- | --- |
| 22 years | 7 / 43 / 67% | 1 / 28 / 60% |
| 31 years | 8 / 47 / 67% | 16 / 52 / 71% |
| 54 years | 11 / 51 / 71% | 27 / 63 / 75% |

Results not affected: the depletion rate without annuities, the welfare gap, the shortfall, the numerical validation, and the housing experiment. This fix also shows that the annuitization share is very sensitive to the price setting; any annuitization share in the report should be read as a result "under the price and return sample used".

**Confirmed bug (second): the average annuitization share included those who died before 65.** The alpha (and annual annuity payment g) returned by simulate\_ann and simulate\_ltc was an array over all 20,000 paths; the alpha of those who died before 65 is 0 and was averaged in anyway, so all annuitization shares were understated by about 12% (survival to 65 is 88.2%; for gamma=2 it is 27.7% vs 31.5% (review\_checks.py, with official medical cost; the 22-year numbers below come from the no-medical long\_sample output, a different setting)). After the fix only those alive at 65 are included (an alive65 mask is also returned). All sections with annuitization shares were rerun with the fixed program and updated. Equity 5%, fairly priced annuity, late-life enjoyment floor 0.3, gamma 1 / 2 / 4: 22 years 1 / 28 / 60% → 2 / 31 / 68%; 31 years 16 / 52 / 71% → 19 / 59 / 81%; 54 years 27 / 63 / 75% → 31 / 72 / 85%. C3 of 3.14 changes from 59% (89/150) to 63% (95/150), the same for all three simulation seeds, and the shares of the other four conclusions are unchanged. The direction and main conclusions did not change; only all the annuitization numbers rise.

**Confirmed bug (third): the fair price of the annuity in the LTC scenario used healthy-person mortality.** LTCPolicy in die\_with\_zero\_ltc.py originally used annuity\_factor (healthy survival) directly to compute the price factor F, but in the cohort at 65 some become disabled and the disabled have higher mortality, so the actual fair price is lower. Measured (check\_code\_issues.py, 22-year sample, ltc\_h0=0.0095): the original F=21.52, the cohort F=20.20, so the original formulation overstated it by 6.5%. After the fix (using annuity\_factor\_ltc), ltc\_rerun.py, ltc\_mort\_sens.py and ltc\_cost\_check.py were rerun and the annuitization shares in the LTC chapter rise: gamma=2, official out-of-pocket, 22 years 16% → 26%, 54 years 53% → 71%; hired caregiver at full cost 8% → 17%, 32% → 52%; the conclusion that "annuitization falls as the disabled's mortality-hazard multiple rises" reverses (it is now slightly rising). The depletion rate without annuities, the welfare gap, the shortfall, the depletion-rate and status table of Section 3.8, and other chapters are not affected. The LTC-cost table in Section 3.18 was updated at the same time. Additional measurement (same script): the annuity payment cap of 2.0, the wealth-grid cap of 80, and the consumption grid nC 60→180 are all negligible (V(w0) changes by about 0.03%).

**Follow-up test 1: benchmark strategies, neutral utility and the depletion-rate denominator (baseline\_check.py).** 22 years, equity 5%, official average medical cost, no annuitization, a single simulation seed. "Utility gap" = the factor by which the benchmark strategy's annual consumption must be multiplied for lifetime utility to catch up with die-with-zero (equivalent annual consumption percentage, excluding bequest utility since b=0). Fixed rules are optimized under the same utility on a grid of withdrawal rates 2%-8% and equity shares 40%-100%; amortization = annuity + current wealth ÷ (95 − age).

| Variant | Benchmark | Utility gap | Depletion rate (cohort / survivors to 65) | Share with a shortfall | Average bequest |
| --- | --- | --- | --- | --- | --- |
| A baseline (gamma=1, with enjoyment weights and memory dividend) | Die-with-zero DP | — | 62.0% / 70.3% | 62.0% | 1.45 |
| A | 4% rule | +8.1% | 36.7% / 41.6% | 36.9% | 4.91 |
| A | Best fixed rule (withdrawal 8%, equity 100%) | +4.6% | 61.6% / 69.8% | 61.6% | 7.13 |
| A | Best amortization (equity 100%) | +5.4% | 26.5% / 30.1% | 27.1% | 8.43 |
| B neutral utility (enjoyment weight=1, memory dividend=0) | Die-with-zero DP | — | 40.1% / 45.5% | 40.2% | 4.54 |
| B | 4% rule | +8.9% | 36.7% / 41.6% | 36.9% | 4.91 |
| B | Best fixed rule (withdrawal 6%, equity 100%) | +5.2% | 51.1% / 58.0% | 51.2% | 11.28 |
| B | Best amortization (equity 100%) | +3.7% | 26.5% / 30.1% | 27.1% | 8.43 |
| C gamma=2 | Die-with-zero DP | — | 42.1% / 47.7% | 42.1% | 2.43 |
| C | 4% rule | +5.6% | 36.7% / 41.6% | 36.9% | 4.91 |
| C | Best fixed rule (withdrawal 5%, equity 80%) | +4.8% | 44.4% / 50.3% | 44.5% | 7.33 |
| C | Best amortization (equity 100%) | +4.4% | 26.5% / 30.1% | 27.1% | 8.43 |

**Reading.** (1) The lifetime-utility advantage of die-with-zero remains, but against rules optimized under the same utility it is only about 3.7%-5.4% of annual consumption, and 5.6%-8.9% against the 4% rule; the "welfare gap" numbers above should not be used to conclude "far better". (2) Under the neutral utility with the enjoyment weights and memory dividend removed, the die-with-zero depletion rate falls from 62.0% to 40.1%, close to the 4% rule's 36.7%, so most of the earlier "die-with-zero depletion rate far above the 4% rule" is a product of the enjoyment weights I set (the older, the less valuable). (3) With survivors to 65 as the denominator the depletion rate is about 4-8 percentage points higher than with the birth cohort as denominator; the earlier report used the cohort denominator. (4) Shortfall: under the original enjoyment weights die-with-zero has 62.0% with a shortfall and an average shortfall of 0.56, the 4% rule 36.9% and 0.29, the price being less bequest left by die-with-zero (average 1.45 vs 4.91). (5) The amortization rule has the fewest shortfalls (27.1%) and its lifetime utility is only 3.7%-5.4% below die-with-zero, making it a stronger benchmark. Limitations: the "best" rule is found on a grid, and in variant A the best withdrawal rate falls on the grid boundary of 8%, so a better one may exist; a single seed; the benchmark rules and the DP both use the 22-year returns (in-sample).

**Follow-up test 2: the 4% rule as a comparison for the shortfall metric.** Section 3.15 originally reported only die-with-zero; it is added here (see group A of the table above): the share of the 4% rule with a shortfall is 36.9%, about half that of die-with-zero (62.0%). So the "62%-72%" in 3.15 must be read together with this benchmark.

**Results of checking the suspected problems raised by the committee (review\_checks.py and reading of the code):**

- Depletion is counted in the very year an annuity is bought with α=1: checked, true but with a small effect. Those with α≥0.95 are only 2.2% at gamma=4 (0% at gamma=1 and 2); the depletion rate of this group is 85.8% against about 45% for the rest, raising the overall depletion rate by about 1 percentage point; the program was not changed, and the depletion rate of annuity groups should be read as a high upper bound.
- simulate\_ltc draws one extra random number u\_dis each year: confirmed, with a small effect. Within the LTC model, the die-with-zero DP and the 4% rule still share the same random numbers (the pairing is unaffected); only the cross-model comparison "LTC vs no LTC" is not on the same paths, and the difference is simulation noise (about 0.3 percentage points); the program was not changed.
- The annuitization average did not exclude those who died before 65: confirmed and fixed (see the second bug above).
- The bequest utility was discounted one year too few (bq\_u one period short, about 2%), used only by early\_giving.py and not affecting the policy; fixed and early\_giving.py rerun (the "welfare gain" in the table changes only in the fourth decimal place (at most about one thousandth), and the conclusion is unchanged); the order of gifts and housing conversion differs between solve and simulate, but the current gift window (parents 58-67) and housing age (75) do not overlap, so there is no effect. The order of gifts and housing conversion was not changed; if the housing age is changed in future, the order must be changed first.
- The 4% benchmark does not include housing cash: true, but housing\_test.py only reports the DP with and without housing and does not compare with the 4% rule, so there is no effect; in a future comparison, the 4% rule must include the housing cash at 75 in its withdrawal base.
- With negative utility (gamma>1, low consumption) the enjoyment discount multiplied on a negative number adds instead: checked and it is not a problem. The utility shift A is the same constant in every year for all states (death is exogenous) and does not change the argmax of optimal consumption; when A is raised so that the utility of all consumption is positive (3.5 for gamma=2, 21.5 for gamma=4), the die-with-zero depletion rate, 4% rule depletion rate, average bequest and annuitization share are identical to the last digit.
- Whether the gross return is negative after the JST shift: it is not; the minimum gross return of every sample after shifting to 5% is above 0 (Japan 0.07, 17 countries 1900-2020 0.08). The pooled sample has only one draw: confirmed to matter. For the 17-country samples 1950-2020 and 1900-2020 with 4 different sampling seeds each (shifted to 5%), the die-with-zero depletion rate is 48%-52%, the 4% rule 14%-21%, the welfare gap +2.9 to +3.4, and gamma=2 annuitization 51%-83%. The direction of the depletion rate and welfare gap is unchanged and the fluctuation is small; the annuitization share fluctuates a lot, and the single-draw numbers in Section 3.16 can only be taken as one point in a range.
- The parameter ranges of the global sensitivity are assumptions (150 draws were run with each of the seeds 100, 101, 102 (after the annuity discount-rate fix), and the shares in which the five conclusions hold are almost the same: C1 100%, C2 22%, C3 63%, C4 15% / 17% / 17%, C5 31%, with Spearman correlations of the parameters differing by no more than 0.06; but this checks only the noise of the simulation draws, not the effect of the parameter ranges and sampling points (the 150 points of the Latin hypercube are fixed)); no multiple-comparison correction was made.
- The programs are now managed with git (local repository only), and old .bak backups were moved to archive/; report numbers are still transcribed by hand, but there are reconciliation scripts (README.md). The one-step rerun run\_all.py and the "chapter → script → output" table are in REPRODUCE.md; the reruns of gap\_metric.py, geo\_block.py, annuity\_stress.py, safety\_net.py, sens\_global\_ce.py and baseline\_check.py were measured to be line-by-line identical to the current output files, and the other scripts have not been rerun and verified one by one; multiseed.py, sens\_global\_seed.py, tw\_age\_table.py and build\_twse\_csv.py need manual changes of settings or external raw files and cannot be reproduced in one step; some old output files are older than the later-changed programs (all those affected by the annuity discount-rate fix have been rerun, and the rest are consistent as seen from later reruns and the comparison newly designated as a regression check).

### 3.20 Robustness of the return settings and the Merton comparison follow-up (geo\_block.py, merton\_diag.py)

This section responds to two concerns raised by the committee: the report's "equity shifted to 5%" only locks the arithmetic mean while the geometric return is in fact much lower; and the simulated paths assume independence across years. Setting: exact solve, no medical cost, average of seeds 100 and 101. **Note: the baseline of this section is no medical cost, while the report's main results use official average medical cost, so the absolute numbers cannot be compared directly with the sections above; look only at direction and relative size.**

**A. Locking the geometric mean.** A constant is added to the simple equity return so that the geometric mean equals the specified value (the control is the original lock of the arithmetic mean at 5%). The die-with-zero depletion rate, the 4% rule and the welfare gap use gamma=1 and annuity replacement rate 0.30; the annuitization column has gamma 1, 2, 4.

| Shift method | Sample | Arithmetic mean | Standard deviation | Geometric mean | Die-with-zero depletion rate | 4% rule depletion rate | Welfare gap | Annuitization gamma=1 / 2 / 4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lock arithmetic 5% (original) | 22 years | 5.00% | 24.3% | 1.99% | 51.4% | 19.9% | +3.50 | — |
| Lock arithmetic 5% (original) | 54 years | 5.00% | 40.1% | -3.35% | 62.4% | 31.6% | +3.12 | — |
| Lock geometric 3% | 22 years | 5.98% | 24.3% | 3.00% | 41.6% | 16.6% | +4.17 | 1% / 26% / 63% |
| Lock geometric 5% | 22 years | 7.92% | 24.3% | 5.00% | 22.8% | 10.9% | +6.25 | 1% / 15% / 54% |
| Lock geometric 3% | 54 years | 10.70% | 40.1% | 3.00% | 27.1% | 17.1% | +6.54 | 16% / 49% / 74% |
| Lock geometric 5% | 54 years | 12.52% | 40.1% | 5.00% | 17.0% | 13.3% | +8.65 | 13% / 42% / 69% |

Reading: (1) The report's original "equity 5%" has a geometric return of only 1.99% in the 22-year sample and -3.35% in the 54-year sample (the standard deviation is large, so arithmetic and geometric means differ greatly), so it is not a neutral level but a pessimistic setting; part of the die-with-zero depletion rates in the sections above (about 51%-73%) comes from this setting. (2) After switching to a geometric lock of 3%-5%, the die-with-zero depletion rate in the 22-year sample falls to 41.6% and 22.8%, and in the 54-year sample to 27.1% and 17.0%; the 4% rule also falls, and the conclusion that die-with-zero lifetime welfare is higher than the 4% rule holds in all four groups (all welfare gaps positive). (3) The gamma=2 annuitization share in the 22-year sample falls from the 31% of Section 3.3 to 26% and 15%, and in the 54-year sample from 72% to 49% and 42%; the higher the equity return, the less attractive the annuity, a reasonable direction. (4) These are only sensitivities to the return level, and no level is "correct"; there is no reliable out-of-sample estimate of the long-run geometric return of Taiwan equities.

**B. Block bootstrap (serial correlation).** The solve still assumes independence across years, and only the simulated paths are replaced with a stationary bootstrap with mean block length L; L=1 equals the original independent draws. Equity shifted to an arithmetic 5%.

| Sample | L | Die-with-zero depletion rate | 4% rule depletion rate | Welfare gap |
| --- | --- | --- | --- | --- |
| 22 years | 1 | 51.4% | 19.9% | +3.50 |
| 22 years | 3 | 53.5% | 15.7% | +2.65 |
| 22 years | 5 | 54.2% | 14.4% | +2.48 |
| 54 years | 1 | 62.4% | 31.6% | +3.12 |
| 54 years | 3 | 63.0% | 31.9% | +2.92 |
| 54 years | 5 | 63.6% | 32.0% | +2.85 |

Reading: after adding serial correlation, in the 22-year sample the die-with-zero depletion rate rises slightly while the 4% rule depletion rate instead falls, and the welfare gap shrinks but stays positive; the 54-year sample is almost unchanged. Limitation: the strategies are still solved under the independence assumption and are not adjusted for consecutive low returns, so what is measured here is the cost of "the model assumption being wrong", not the optimal strategy once serial correlation is considered.

**C. Diagnosis of the equity-share gap versus Merton (merton\_diag.py).** The equity-share gap in Section 3.13 B (DP 0.85, analytic 0.96) I originally guessed to come from the solver using only 3,000 return draws per period. This time, in the same no-income, no-mortality, no-medical gamma=2 setting, the number of draws and the number of equity-share grid points were varied:

| Solve draws | Equity-share grid points | DP equity share at 51 | DP equity share at 57 | Analytic |
| --- | --- | --- | --- | --- |
| 3,000 | 21 | 0.850 | 0.850 | 0.96 |
| 3,000 | 101 | 0.850 | 0.850 | 0.96 |
| 20,000 | 21 | 0.950 | 0.950 | 0.96 |
| 20,000 | 101 | 0.970 | 0.970 | 0.96 |

Reading: refining the equity-share grid does not change the result at 3,000 draws (0.850), and the gap disappears when the draws are increased to 20,000 (0.950-0.970 vs 0.96), so the equity-share gap is mainly solver sampling error and the earlier guess is supported; the exact solve with historical returns (all historical years equally weighted) is unaffected by this error. Limitations: (1) This time only the equity share was examined; the consumption-to-wealth gaps of -2.6%, -1.6%, -0.6% were not measured again; (2) the fifth configuration (finer wealth and consumption grids) did not finish for lack of memory; (3) the "optimal share on the same sample" column additionally printed by the diagnostic program is all 0.000 because the program used the wrong direction of extremum for gamma>1 (the maximum of E\[R^(1-gamma)\]/(1-gamma) should be taken), which has been fixed; another small program, merton\_same\_sample.py, computes this column alone: the single-period optimal equity share on the same sample is 0.853 with 3,000 draws and 0.970 with 20,000, almost identical to the DP's 0.850 and 0.970 in the table above, that is, the DP finds the optimum of that sample and the gap comes from sampling error. Each setting still has only one solve seed (solve\_seed=0), and the fixed merton\_diag.py was not rerun in full (the fifth, densest configuration would take several GB up to 19 GiB of memory and was removed from the script).

**Impact on the conclusions.** Die-with-zero lifetime welfare being higher than the 4% rule holds under all return settings, but this is internal consistency of the model (see 3.14), not a test against reality; the absolute level of the depletion rate (including "die-with-zero depletion rate above the 4% rule") depends heavily on the return level and on whether serial correlation is counted, and the depletion-rate numbers in Section 4.1 and the abstract must be read together with "equity 5% is an arithmetic mean and the geometric return is low".

### 3.21 Annuity pricing stress test (annuity\_stress.py)

Sections 3.3 and 3.4 tested only loadings of 15% and 30%. This section widens the loading grid and converts discount rates and mortality improvement into equivalent loadings. Setting as in Section 3.3: exact solve, equity shifted to an arithmetic 5%, annuity replacement rate 0.30, late-life enjoyment floor 0.3, average of seeds 100 and 101; the annuitization share is measured among survivors to 65. The welfare gain is the comparison with the same gamma and the same sample when annuities cannot be bought, in utility units, and is not comparable across gamma.

**A. Loading grid.** Each cell is "annuitization share / welfare gain".

| Sample | gamma | 0% | 10% | 20% | 30% | 40% | 60% | 80% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 22 years | 1 | 2% / +0.003 | 0% / +0.001 | 0% / +0.000 | 0% / +0.000 | 0% / +0.000 | 0% / +0.000 | 0% / +0.000 |
| 22 years | 2 | 31% / +0.144 | 19% / +0.057 | 7% / +0.016 | 2% / +0.004 | 1% / +0.000 | 0% / +0.000 | 0% / +0.000 |
| 22 years | 4 | 68% / +1.345 | 59% / +0.883 | 49% / +0.518 | 36% / +0.259 | 25% / +0.105 | 2% / +0.003 | 0% / +0.000 |
| 54 years | 1 | 31% / +0.061 | 10% / +0.012 | 1% / +0.002 | 0% / +0.000 | 0% / +0.000 | 0% / +0.000 | 0% / +0.000 |
| 54 years | 2 | 72% / +0.501 | 55% / +0.265 | 37% / +0.111 | 16% / +0.031 | 2% / +0.004 | 0% / +0.000 | 0% / +0.000 |
| 54 years | 4 | 85% / +2.368 | 78% / +1.755 | 71% / +1.216 | 59% / +0.765 | 48% / +0.417 | 20% / +0.041 | 0% / +0.000 |

**B. Equivalent loading of the discount rate and mortality improvement.** If the insurer prices with a lower discount rate or more optimistic mortality, the price factor F rises, which for the buyer has the same effect as a loading. The table below shows how much higher F is than the fair price. In the 22-year sample the mean bond return is only 0.09%, so "1% lower" means a negative real discount rate.

| Pricing assumption | 22-year sample | 54-year sample |
| --- | --- | --- |
| Pricing discount rate 1% lower | +13.6% | +12.1% |
| Pricing discount rate 2% lower | +30.3% | +26.8% |
| Insurer assumes mortality improvement (2 extra years of life) | +7.3% | +6.2% |
| Insurer assumes mortality improvement (5 extra years of life) | +17.5% | +14.9% |
| Discount rate 1% lower plus 2 extra years | +22.8% | +19.9% |

**Reading.** (1) Annuity demand is very sensitive to price: at gamma=2 in the 22-year sample, a 20% loading leaves only 7% and a 40% loading 1%; the 54-year sample holds up to a 40% loading (2%). gamma=4 tolerates high prices best: in the 22-year sample a 60% loading still leaves 2%, and in the 54-year sample 20%, reaching zero only at 80%. At gamma=1 in the 22-year sample the fair price already gives only 2%, and a 10% loading gives 0%. (2) After converting discount rates and mortality into loadings, assuming a discount rate 1% lower and mortality improvement of 2 extra years (an equivalent loading of 22.8%; this set of assumptions is mine, with no Taiwan quote to compare against) is enough to bring the gamma=2 annuitization in the 22-year sample to single digits and the gamma=2 in the 54-year sample to between 37% (loading 20%) and 16% (loading 30%). So the "gamma=2 annuitization 31% / 72%" of Section 3.3 is an upper bound at the fair price, not the expected actual purchase. (3) Break-even: because the model allows alpha=0, the welfare gain from buying an annuity cannot be negative, and break-even means the smallest loading at which the annuitization share falls below 1%; reading the table above, about 10%, 40%, 80% for gamma 1, 2, 4 in the 22-year sample, and about 30%, 60%, 80% in the 54-year sample (grid spacing 10-20 percentage points; not exact values). (4) At loadings of 20% and above the welfare gain is mostly below 0.1, small compared with simulation noise; only gamma=4 remains clearly positive.

&#91;embedded content: annuity\_stress.py, output run\_annuity\_stress.txt (gamma=2, average of two simulation seeds)\]

**Limitations.** Only the price is changed, not the form of the annuity payment: this is a real (inflation-adjusted) lifetime annuity, while the products found in Taiwan are nominal annuities (Section 3.18), whose real value is eroded by inflation, equivalent to another layer of hidden loading. Not considered: that annuity buyers usually live longer than average (self-selection, favorable to the buyer), taxes, and insurer insolvency risk. Mortality improvement is approximated by an overall shift of "N extra years", not an age-specific improvement trend. This loading grid was not redone for the public pension at replacement rate 0.30 and other scenarios (medical, LTC), and the loading tests in the LTC scenario keep the existing chapter results. There are only two seeds, and the third decimal place of the welfare gain is noise (the -0.000 in the table is noise).

### 3.22 Variant with the safety net inside the decision (safety\_net.py)

The committee pointed out that in the original model, when cash on hand is below the minimum living consumption, the shortfall is filled for free by the safety net and does not enter the decision, which amounts to free insurance and distorts the depletion-rate and shortfall comparisons above. This section lets the shortfall enter utility: each year shortfall = minimum living consumption minus cash on hand after paying medical cost (counted only when positive), and utility is reduced by kappa times the shortfall; kappa=0 is the original model. The DP is re-solved and saves more to avoid a shortfall; the simulated welfare always subtracts the same penalty, so the DP, the 4% rule and the amortization rule are all compared with the same penalized utility. kappa has no Taiwan data to calibrate it and is only a range: at gamma=1 the marginal utility at the minimum living consumption is about 4 times the enjoyment weight, and the penalty is not multiplied by the enjoyment weight, and old-age marginal utility is only about half that at 65; so kappa of about 2 to 4 corresponds to "the money filled in has almost no value to you" around 65, and kappa=4, 8 is for old age already heavier than having no safety net at all, which can be read as including stigma or screening cost. This interpretation holds only for gamma=1; at gamma=2 the marginal utility is larger. Setting: 22-year sample, equity shifted to an arithmetic 5%, official average medical cost, exact solve, annuity replacement rate 0.30, no annuitization, average of seeds 100 and 101.

| gamma | kappa | DP(kappa) depletion rate | DP(kappa) share with a shortfall | DP(kappa) average bequest | Original model DP(0) share with a shortfall | Welfare gap DP(kappa)−DP(0) | DP(kappa)− 4% rule | DP(kappa)− best amortization | 4% rule depletion rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0 | 61.9% | 61.9% | 1.46 | 61.9% | +0.000 | +2.630 | +1.816 | 36.6% |
| 1 | 2 | 41.6% | 42.6% | 1.82 | 61.9% | +0.067 | +2.519 | +1.639 | 36.6% |
| 1 | 4 | 25.3% | 27.0% | 2.11 | 61.9% | +0.296 | +2.571 | +1.625 | 36.6% |
| 1 | 8 | 15.0% | 16.8% | 2.41 | 61.9% | +0.870 | +2.790 | +1.713 | 36.6% |
| 2 | 0 | 42.2% | 42.2% | 2.42 | 42.2% | +0.000 | +2.283 | +1.825 | 36.6% |
| 2 | 2 | 36.8% | 37.0% | 2.60 | 42.2% | +0.017 | +2.273 | +1.750 | 36.6% |
| 2 | 4 | 30.9% | 31.6% | 2.75 | 42.2% | +0.069 | +2.300 | +1.710 | 36.6% |
| 2 | 8 | 20.3% | 21.8% | 2.96 | 42.2% | +0.270 | +2.448 | +1.727 | 36.6% |

**Reading.** (1) "Die-with-zero depletion rate above the 4% rule" is highly sensitive to how much the shortfall costs: at gamma=1 the 61.9% at kappa=0 falls to 41.6% at kappa=2 and 25.3% at kappa=4, already below the 4% rule's 36.6%; at gamma=2 it is only slightly below the 4% rule at kappa=4 (30.9%). So part of the earlier "die-with-zero depletion rate above the 4% rule" comes from the assumption that "the safety net is free insurance", and the committee's suspicion is partly supported (kappa is not calibrated, and kappa=4, 8 is heavier than having no safety net at all). (2) After the shortfall enters the decision, the DP's lifetime utility is still above the 4% rule and the best amortization rule (all welfare gaps positive), but this is measured with the penalized DP's own utility function and is internal consistency of the model (see 3.14). (3) The value of "knowing the shortfall is costly" (the welfare gap of DP(kappa) against the original model DP(0)) rises with kappa: at gamma=1 from +0.067 (kappa=2) to +0.870 (kappa=8), and the original model's policy clearly ignores this risk when kappa is large (the share with a shortfall is still 61.9%). (4) The cost is a larger average bequest (at gamma=1 from 1.46 to 2.11 (kappa=4)), that is, spending a little less; the more one fears a shortfall, the less one "dies with zero".

&#91;embedded content: safety\_net.py, output run\_safety\_net.txt (22-year sample, equity arithmetic 5%, average of two simulation seeds)\]

**Limitations.** kappa has no data to calibrate it; the penalty is proportional to the shortfall (linear), and there is no simulation of means testing (assets must be used up first to receive aid), family support, or caps on assistance; the 4% rule and the amortization rule were not re-optimized to a version that "knows the shortfall is costly" (they are only charged the same penalty in the comparison), so the DP's gap over them is biased high; tested only without annuitization and in a single sample setting; two simulation seeds.

### 3.23 Life-cycle path, nominal pension and tax scenarios (plot\_lifecycle.py, plot\_nominal\_pension.py, plot\_tax\_scenarios.py, low\_noise\_rerun.py)

This section answers three questions at once: what the die-with-zero path looks like at each stage of life (wealth, consumption, investment), how much it changes if the pension is not indexed to inflation, and how much it changes when taxes are added. Everything uses the baseline parameters and the die-with-zero policy (b=0), survivors only, in multiples of annual pre-tax working-life income. "Annual investment" means net saving, that is, after-tax income minus consumption (negative means drawing down wealth); it does not include market returns. The solver uses 500 return scenarios (default 120) and every result is the average over 5 seeds (per-age percentiles are computed per seed, then averaged). The single-seed version drawn earlier was biased high: median wealth at 65 was 7.16 in the seed first used, against 5.11 as a 5-seed average (seed standard deviation of the baseline is 0.97, nS=500), so no absolute level from a single seed should be quoted.

![Life-cycle path](lifecycle_stages.png)

| Age | 30 | 40 | 50 | 60 | 65 | 70 | 80 | 90 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wealth (median) | 0.50 | 2.57 | 3.81 | 4.48 | 5.11 | 2.98 | 0.25 | 0.00 |
| Consumption (median) | 0.79 | 0.94 | 1.07 | 1.09 | 1.02 | 0.88 | 0.51 | 0.40 |
| Annual investment (median) | +0.21 | +0.06 | -0.07 | -0.09 | -0.62 | -0.48 | -0.11 | 0.00 |

**Stages (medians).** Accumulation until about age 45: income exceeds consumption and the net flow into wealth is positive. Plateau from 45 to 65: consumption exceeds income (peak about 1.1 near age 56), and wealth still rises to its peak at 65 only through investment returns. Drawdown from 65 to about 86: wealth is spent down and net investment is most negative right after retirement (about -0.62), shrinking as wealth runs out. Tail after about 86: wealth is zero and consumption equals the pension (0.4). The tail is the price of b=0: the P90 curve lives longer, but the policy keeps no extra buffer for them.

**Nominal pension.** The model gained a parameter pension\_infl (default 0, which leaves all earlier results unchanged). In the comparison case the pension is a fixed nominal amount eroded by 2% a year after 65 (real value 0.40 at 65, 0.30 at 80, 0.20 at 99), and the policy is re-solved.

![Nominal pension comparison](nominal_pension.png)

| Gap to baseline (5-seed paired, mean ± standard error) | Wealth at 65 | Consumption at 65 | Consumption at 80 | Consumption at 90 | Lifetime consumption |
| --- | --- | --- | --- | --- | --- |
| Nominal pension, inflation 2% | +0.59 ± 0.01 | -0.02 ± 0.01 | -0.02 ± 0.00 | -0.15 | -1.14 ± 0.02 |

Knowing the pension will shrink, the policy saves about 11.5% more by 65, spends slightly less in the 65-80 window, and the wealth gets used up two to three years later (median wealth at 80 is 0.69 against 0.25). From the mid-80s consumption falls below the baseline (0.31 against 0.40 at 85) and from 90 it is 0.25 against 0.40; the 0.15 gap at 90 is deterministic because both are pinned by the consumption floor. Lifetime consumption is about 2.4% lower.

**Taxes.** The model gained three parameters, all default 0: tax\_work (effective tax rate on working income), tax\_pension (on pension income) and tax\_gain (tax on the positive part of the portfolio return each year, losses not offset). The scenarios are: 10% on working income; and 10% on working income plus 10% on investment gains. The rates are illustrative assumptions, not Taiwan's tax schedule.

![Tax scenarios](tax_scenarios.png)

| Gap to baseline (5-seed paired, mean ± standard error) | Wealth at 65 | Consumption at 50 | Consumption at 65 | Consumption at 80 | Lifetime consumption |
| --- | --- | --- | --- | --- | --- |
| Working-income tax 10% | -0.89 ± 0.04 | -0.10 ± 0.00 | -0.09 ± 0.01 | -0.04 ± 0.00 | -4.15 ± 0.04 |
| 10% + gains tax 10% | -2.21 ± 0.11 | -0.13 ± 0.00 | -0.21 ± 0.01 | -0.10 ± 0.02 | -6.35 ± 0.12 |

Baseline lifetime consumption (median, undiscounted) is 48.3, so the working-income tax removes about 8.6% and adding the gains tax about 13%; wealth at 65 falls by about 17% and 43%. Consumption at 90 is unchanged because it is pinned by the pension and the consumption floor. The gains tax lowers wealth more than consumption: the policy accepts a lower peak and spends the remaining wealth over a shorter drawdown (wealth runs out around age 82 instead of 85).

**Reading.** (1) The direction and rough size of all three effects are stable once noise is reduced; the paired standard errors are small because the scenarios share seeds. (2) The absolute levels (for example 5.11 at 65) carry a seed uncertainty of about plus or minus 1, so quote the gaps rather than the levels. (3) Tax and inflation do not change the stage structure (accumulation, plateau, drawdown, tail); they shift the ages and lower or reorder the amounts.

**Limitations.** The tax rates and the 2% inflation are assumptions, with no Taiwan calibration (Taiwan's progressive schedule, exemptions, the securities transaction tax and dividend taxation are not modeled); the gains tax is applied to the whole portfolio return rather than to dividends and capital gains separately, and tax\_pension was left at 0 in these scenarios. Amounts remain in multiples of pre-tax income, so after-tax income is below 1.0 in the tax scenarios. In the nominal-pension case, when the real pension falls below the minimum living consumption (0.25, from about age 90) the model still lets consumption sit at 0.25 with the gap unfunded, so late-age consumption is optimistic. Only 5 seeds were used, and a paired standard error covers solver and simulation noise only, not the uncertainty of the assumed rates. Inflation is deterministic; there is no random inflation shock and no correlation between inflation and returns.

&#91;embedded content: plot\_lifecycle.py, plot\_nominal\_pension.py, plot\_tax\_scenarios.py, low\_noise\_rerun.py; outputs run\_lifecycle\_stages.txt, run\_nominal\_pension.txt, run\_tax\_scenarios.txt, run\_low\_noise\_rerun.txt\]

## 4 Discussion

In this model, the claims of *Die with Zero* hold only under some conditions. By the global sensitivity of 3.14, three tiers: the robust one is "die-with-zero beats the benchmark rule optimized under the same utility, under its own utility function" (the equivalent-annual-consumption gap is positive across 150 parameter draws, median about 5.2%; the earlier "welfare higher than the 4% rule" is internal consistency of the model); the conditional ones are "a high annuitization share" (63%) and "die-with-zero depletion rate above the 4% rule" (22%), depending mainly on gamma and the minimum living consumption; the ones that need more extreme parameters are "a net-worth peak at ages 45-60" (15%) and "early giving to children" (31%). These shares are results within the assumed ranges I set and are not real-world probabilities.

### 4.1 Main findings

1. **RQ1:** Under every return level, sample length and medical and LTC scenario tested in this study, the lifetime welfare of the die-with-zero strategy is higher than that of the 4% rule (this is internal consistency of the model; in the global sensitivity the equivalent-annual-consumption gap against the optimized benchmark is also positive in all 150 draws, median about 5.2%; at equity 5% it is +2.2 to +3.5, under raw returns +13.9 to +16.3), but at equity 5% about 51% (22 years) to 62% (54 years) of people run out of wealth after retirement, much higher than the 20%-32% of the 4% rule; yet this is a single-point result, and in the global sensitivity only 22% of the parameter combinations show a higher die-with-zero depletion rate (Section 3.14), and it is highly sensitive to whether the safety net is free, to the enjoyment weights and to the geometric level of returns (Sections 3.19, 3.20, 3.22; for example, when the shortfall has a cost and kappa=4, the die-with-zero depletion rate at gamma=1 falls to 25.3%, below the 4% rule's 36.6%). The single-point figures above are for gamma=1; for gamma=2 they are 42.2% vs 36.6%. Under raw Taiwan returns (12.77%, 17.9%) the depletion rates of both are low (almost all within 10%), and the conclusion is not as sharp; with the lower cross-country long-run returns the die-with-zero depletion rate is 4.5%-41% (Section 3.16).
2. **RQ2:** Annuity demand is determined mainly by gamma: with a fair price and a late-life enjoyment floor of 0.3, the annuitization shares for gamma 1, 2, 4 are about 2%, 31%, 68% in the 22-year sample and about 31%, 72%, 85% in the 54-year sample (Section 3.3; the annuity pricing discount rate has been fixed, see 3.19). With a price 30% higher, gamma=2 falls to about 2% in the 22-year sample (16% in the 54-year sample; see Section 3.21). With no decline of late-life enjoyment capacity (floor raised from 0.3 to 1.0) it is 10 to 26 percentage points higher in the 22-year sample, a smaller effect than gamma.
3. **RQ3:** The net-worth peak mostly falls on the retirement date rather than the book's ages 45-60 (in the global sensitivity only 15% of combinations have it at 45-60, which needs high lam and low gamma), and the spending peak depends on returns and gamma; see 3.6. The memory dividend only brings consumption forward a little (+0.06 at 35) while the depletion rate rises by about 9 percentage points (Rule 2, 3.2); early giving to children depends mainly on the altruism weight, and the model favors early giving (Rule 5, 3.5).
4. **RQ4:** Out-of-pocket medical cost raises the die-with-zero depletion rate by 7 to 11 percentage points and the 4% rule's by 15 to 17 percentage points; LTC disability adds another 1.1 to 5 points, but in 79%-93% of disabled years cash on hand is insufficient to pay the minimum living, which is absorbed by the safety net or family; the shortfall metric in Section 3.15 measures this: at equity 5% with medical cost added, about 62% to 72% of people have years in which they cannot afford the minimum living, and with hired caregivers at full cost the average shortfall is 2.4 times that of official medical cost (22 years). The most noticeable effect of LTC disability is on the gamma=2 annuitization share (22 years 31%→26%, 54 years 76%→71%; 17% and 52% at full cost of hired caregiver), and the higher the care cost, the more it falls; the higher the multiple of the disabled's mortality hazard, the more, if anything, a fairly priced annuity is bought, slightly.
5. **RQ5:** Sampled solves are unstable and do not converge monotonically, and only the exact solve is stable; extending the sample to 54 years does not change the direction but raises the volatility of returns, and the largest influence remains the equity return level.

### 4.2 Item-by-item assessment of the book's rules

| The book's rule | Assessment | Basis |
| --- | --- | --- |
| 1 Maximize experiences | A premise of the model; not tested | The enjoyment weights are an assumption; the literature supports experiential consumption being happier, but that is from questionnaires |
| 2 Memory dividend | Direction consistent, small magnitude | Memory dividend from 0 to 100%: consumption at 35 +0.06, wealth at 65 −26%, depletion rate +9 percentage points (Section 3.2) |
| 3, 4 Die with zero; underspending is also waste | Holds on welfare (internal consistency of the model; advantage over the optimized benchmark median about 5.2%); the depletion-rate gap is conditional | The welfare gap is positive in all scenarios; a depletion rate above the 4% rule holds in only 22% of the global draws, depending mainly on gamma and the minimum living consumption (Section 3.14), and is highly sensitive to whether the safety net is free (Section 3.22) |
| 4 Buy an annuity if you fear running out | Holds conditionally | Dominated by gamma; a high price and LTC disability lower the gamma=2 demand |
| 5 Give to children early | Conditional, an illustrative experiment: the result depends on the altruism weight b, and the model favors early giving | At b=0.3 with unabundant assets almost nobody gives; at b=1.0 22%-93% give (Section 3.5) |
| 6 Do not let life become routine (enjoyment capacity falls with age) | Holds conditionally | The effect of the floor is smaller than that of gamma |
| 7 Time buckets | An illustrative experiment, highly simplified | When the value is high almost every bucket is used, in the first one or two years of the window; the depletion rate at the 5% level is +3 to +7 percentage points (Section 3.6) |
| 8 Net-worth peak at ages 45-60 | Different from the book; appears only under more extreme parameters (15% of global draws) | The model's peak is at the retirement date (60, 65, 70), and only at a public-pension replacement rate of 0.7 does it move forward to ages 46-50; after adding labor supply, with a high enough value of free time (lam≥0.4) and gamma=1 it moves forward to 49-56 (Section 3.6) |
| 9 Take the greatest risks when the loss is smallest (asymmetric risk of life choices) | Not tested | The book refers to life choices such as career and moving, not equity allocation; the earlier misreading has been corrected |

### 4.3 Relation to the literature

- **Why the elderly do not spend down:** De Nardi et al. stress that medical-spending risk is the main reason retirees hold on to wealth. This study is consistent in direction: out-of-pocket medical cost raises the depletion rate, but by a smaller amount, partly because I hand the part that cannot be paid to the safety net, which underestimates the effect of medical and LTC costs on saving, so I cannot use these results to refute or support them.
- **The annuity puzzle:** at higher gamma the model predicts heavy annuity buying (gamma=4 about 68% in the 22-year sample and about 85% in the 54-year sample); compared with the fact that few people actually buy annuities, this shows from one angle that the measurement of gamma and the price are the key. I have no actual Taiwan annuity quotes and did not model the bequest motive.

### 4.4 Limitations

- **Official data system:** the calibration parameters include media-reported figures (retirement annuity, average salary), and the LTC disability data are mainly from search abstracts; mortality at 85 and above is extrapolated.
- **Return samples:** 22 years is too short and on the high side, 54 years includes a reconstructed series and a bubble period; bonds count only the coupon; "equity 5%" locks only the arithmetic mean, and the geometric return in the 22-year sample is about 1.99% (Section 3.20). The cross-country JST samples (3.16) draw only 300 country-years and assume iid returns (the block bootstrap was done only for the 22- and 54-year samples in Section 3.20); with 4 different sampling seeds for the pooled 17-country sample, the die-with-zero depletion rate is 48%-52% and gamma=2 annuitization 51%-83% (Section 3.19).
- **Model:** only one person is simulated, with no income volatility, no exchange rates (housing is only the one-off conversion demonstration of 3.17), no long-term-care insurance, no children or spouse, and no borrowing; taxes are not in the main results (Section 3.23 gives illustrative scenarios with assumed rates), and the pension is assumed fully indexed to inflation except in the 3.23 comparison. Medical and care costs that cannot be paid are absorbed free by the safety net, and in the original model the shortfall does not enter the decision; after the shortfall is made costly in Section 3.22, the result that the die-with-zero depletion rate is above the 4% rule is highly sensitive to this assumption.
- **Assumptions:** initial wealth, time preference, the enjoyment-capacity curve, memory dividend, gamma, the age distribution and dispersion of out-of-pocket medical cost, the age distribution of the disability rate, and the mortality hazard of the disabled.
- **Uncalibrated parameters and numerical validation:** gamma, the free-time discount lam, the altruism weight and the disability parameters have no Taiwan data; the ranges in 3.14 are assumptions; the global sensitivity was rerun with 3 simulation seeds (the shares in which the conclusions hold are almost unchanged, with sampling points and ranges fixed), and the other experiments use a single seed; the branch models (labor supply, LTC, early giving, time buckets) did not each get a grid-convergence check; the consumption-ratio error in the Merton comparison exceeds 1% when young (3.13).
- **Understanding of the book:** the body text and notes of the book were read in full; the fulfillment-score program mentioned in the appendix was not obtained and cannot be compared; the details of the author's "optimal net-worth peak" simulation are not public.
- This is a model for education and research and is not investment advice.

### 4.5 Future research

1. **Early giving to children (Rule 5):** add "gifts during life" to the model, using the book's Chapter 5 ages of 26-35 as the gift-timing assumption, to test whether giving early really beats leaving it to the end. Section 3.5 has done an illustrative experiment, but the child youth bonus and the altruism weight are assumptions and the model favors early giving; the next step is to calibrate with Taiwan's birth-age and gift-tax data and to rerun it in models with annuities and LTC.
2. **Time buckets (Rule 7):** Section 3.6 has done an illustrative experiment, but it is highly simplified: only one experience per bucket, a hard window, an assumed experience value mu, and no calibration of the number of buckets, costs and window width with data. Next: allow several, repeatable experiences per bucket, change the window to a soft window where "how far it can be postponed is limited but not zero", and use a bell-shaped density concentrated on the left for experiences (as the book says); use the questionnaire (4.6) to survey the lists of experiences and ages people actually write down, to estimate mu and the window; and rerun in models with annuities and LTC, because the current increase in the depletion rate (4 to 7 percentage points) was measured with only a single simulation seed.
3. **Find the book's details:** read the original texts of the studies cited in the book's notes (Finkelstein et al. 2013, Hurd 1992, Chou et al. 2003, EBRI 2018, etc.).
4. **More realistic modeling of medical and LTC costs:** do not let the safety net absorb the shortfall automatically (3.15 only measures the shortfall after the fact; 3.22 tested the variant where the shortfall enters utility, but without means testing or assistance caps), add long-term-care insurance, and look up the quotes available for products in Taiwan and for a lifetime annuity at 65.
5. **More complete sensitivity:** Section 3.14 has done a 10-parameter global sensitivity, and Section 4.6 proposes a calibration questionnaire design (not yet implemented); the data needed are in 3.18: a quote for an immediate annuity at 65, mortality of the disabled, wealth and housing by age, the original values of the Ministry of the Interior's marital-status table; not yet included are the growth rate of the disability rate with age, the growth rate of out-of-pocket medical cost, initial wealth and discounting, and actual annuity quotes have not been obtained either (the block bootstrap was done only in a simplified version in Section 3.20).

### 4.6 Calibration questionnaire design (a proposal, not yet implemented)

The parameters that most affect the conclusions, gamma, the free-time discount lam, the altruism weight b and the disability parameters, together with the experience value mu and window of the time buckets, have no Taiwan data. The table below is my proposed question set and the parameters each maps to; the questions have not been pretested, and I did not check them against the original scale literature.

| Question set | What is asked | Corresponding parameter |
| --- | --- | --- |
| Monetary gambles | A continuous series of hypothetical choices "50% chance of doubling lifetime income, otherwise reduced", probed from coarse to fine until the indifference point | gamma (can be used to check whether the 1-4 range is reasonable) |
| Retirement and free time | "If you retired one more year earlier, how much of annual income would you give up", and choices on part-time work | lam (free-time discount) |
| Bequests and giving to children | The hypothetical exchange ratio between own spending and leaving to children, and the amounts and ages actually given or planned | b, child youth bonus |
| Disability and care | Difficulty with ADL/IADL, years experienced, actual care spending and hours of family care | Growth of the disability rate with age, care cost, mortality of the disabled |
| Housing and family | Owner-occupied, net housing equity, willingness to downsize or use a reverse mortgage, spouse's age and income | H and the conversion age in 3.17, a future spouse model |
| List of experiences | Ask respondents to list the experiences they want (travel, physical activities, time with family, etc.), recording for each the expected cost, the latest age they would be willing to postpone to, the physical demands, and whether they have postponed it before; also ask "if you do not do it now, how much less satisfaction would you get from it five years later" | mu of the time buckets, window width and degree of postponability, experience cost K, number of buckets (Rule 7); can also be used to estimate the memory-dividend weight (Rule 2) |

**Inverse calibration.** The model parameters obtained from a questionnaire have expression error, so it is advisable to also back them out from objective data: choose parameters so that the model's age-specific wealth, consumption and annuity purchase rate are closest to actual statistics. I have not found wealth statistics by age in Taiwan, only income and consumption by age (the household survey), so for now at most the consumption curve can be used for the inversion, with very weak identification, and gamma and beta are hard to separate.

**Sample and analysis.** Stratified sampling by ages 40-70 is recommended, with at least several hundred people per stratum; first use a small sample to pretest whether the questions are understood; report the distribution of each parameter and not just the mean, and then plug the distributions directly into the global sensitivity of 3.14 in place of the current self-set ranges. This is a design proposal, and no power calculation of the sample size was done.

## 5 Conclusion

In a life-cycle model calibrated to official Taiwan data, the claims of *Die with Zero* hold only under some conditions. The robust result is that die-with-zero, under its own utility function, has higher lifetime utility than the benchmark rule optimized under the same utility (the equivalent-annual-consumption gap is positive across 150 uncalibrated parameter draws, median about 5.2%, but this is measured with die-with-zero's own utility function and is not a test against real wellbeing; the welfare gap against the 4% rule is internal consistency of the model). The conditional results are that the probability of depleting wealth after retirement is higher than for the 4% rule (about 51% at a single point of equity 5%, and about 62% after adding medical cost, but only 22% of the combinations in the global sensitivity are like this; when the shortfall has a cost, when the enjoyment weights are removed, or when the geometric return is locked, the gap shrinks or reverses; see Sections 3.19, 3.20, 3.22), and that the annuitization share is high (63%, dominated by gamma). The shortfall by which people cannot afford even the minimum living after paying medical costs is large (at equity 5%, about 62% to 72% of people have such years), a part that was originally absorbed by the safety net and is invisible in the depletion rate. All conclusions hold only within the assumed ranges I set, and gamma, the value of free time and the disability parameters have no data to calibrate them.

The book's "optimal net-worth peak at ages 45-60" appears in the model only with earlier retirement and a very high public pension, or a very high value of free time together with low risk aversion, and otherwise falls on the retirement date; "take the greatest risks when the loss is smallest" refers to life choices and was not tested in this study; "time buckets" and "early giving to children" are only illustrative experiments (time buckets are highly simplified; the early-giving result depends mainly on the altruism weight, and the model favors early giving). Under cross-country long-run returns the direction is consistent and the numbers vary with the return level; converting housing to cash late in life can clearly reduce the shortfall (illustrative, with assumed values), and a spouse is not yet modeled; actual quotes for immediate annuities were not found and the annuity price remains an assumption; Section 3.18 used data to fill in assumptions, and only the cost of a hired caregiver and the order of magnitude of housing yielded figures worth referencing, mostly secondhand compilations. This is a model for education and research; it is not computed from anyone's assets and age and is not investment advice.

## Glossary

| Term | Meaning |
| --- | --- |
| Die with zero (剩零) | In the model, the optimal consumption strategy that "maximizes lifetime utility with bequest utility weight b=0" (solved by dynamic programming) |
| 4% rule | The conventional rule of withdrawing 4% of wealth at 65 each year (fixed in real terms) from age 65, with 60% equities |
| Exact solve | Solving directly with all historical return years (equally weighted), without sampling from a distribution, which removes solver noise |
| gamma | Relative risk-aversion coefficient (CRRA); 1 is log utility, and the larger it is, the more one wants to smooth consumption |
| Enjoyment weight | The weight by which enjoyment capacity falls with age (the floor is set by health\_floor), plus the memory dividend when young |
| Depletion rate | The share of people whose cash on hand falls below 0.05 (multiple of annual income) in some year after retirement; by default the birth cohort is the denominator |
| Shortfall | The part by which cash on hand after paying medical costs is insufficient for the minimum living consumption, which is filled by the safety net |
| Safety net | The model assumes minimum living consumption is guaranteed and the shortfall is filled for free (Section 3.22 gives the shortfall a cost) |
| Fair price / loading | The annuity price computed from the model's mortality and bond return is the fair price; the loading is the percentage the insurer adds |
| Annuitization share | The share of wealth used to buy a lifetime real annuity at 65 (measured among survivors to 65) |
| Equivalent annual consumption gap (CE) | The factor (1+CE) by which the benchmark strategy's annual consumption must be multiplied to catch up with die-with-zero's lifetime utility |
| Arithmetic / geometric mean | The arithmetic mean and the compound mean of returns; the larger the standard deviation, the further the geometric mean falls below the arithmetic mean |
| Internal consistency of the model | A result that follows necessarily from the model's setup and is not a test against reality (example: an optimized strategy cannot lose to any rule under its own utility) |
| Block bootstrap | Drawing historical years in simulation with a stationary bootstrap (mean block length L, circular continuation), preserving serial correlation; the solve still assumes independence across years (Section 3.20) |
| Global sensitivity | Drawing 150 Latin hypercube samples within assumed parameter ranges and counting the share in which a conclusion holds |

## Data sources and reproducibility

Data were obtained on 2026-11-25. All programs and outputs are in the project folder; the exact solve has no randomness, and rerunning with fixed random seeds gives line-by-line identical results; the noise between different simulation seeds is about 0.3 percentage points.

### Official data

| Data | Source |
| --- | --- |
| Abridged life table (ROC year 113) | Ministry of the Interior, Department of Statistics, "Abridged Life Tables" e-book |
| CPI | DGBAS Price Statistics Monthly, No. 670 |
| 10-year government bond yield, rediscount rate | Central Bank interest-rate statistics |
| Capitalization-weighted total return index | Taiwan Stock Exchange API |
| Year-end close of the capitalization-weighted price index (1967-2024) | Reproduced by Wikipedia; only two years were checked against a TWSE special issue |
| Out-of-pocket medical cost | MOHW "National Health Expenditure, ROC Year 113" (2026-02), DGBAS National Statistics Bulletin No. 231 |
| LTC disability | Statement of a MOHW deputy minister in June 2025, Ministry of Labor migrant-worker survey (search abstracts) |
| Retirement annuity, average salary | Bureau of Labor Insurance and DGBAS (as reported by the media; original files not read) |

There is also DGBAS "ROC Year 114 Household Income and Expenditure Survey Report", Appendix Table 3 (by age group of the household head, [stat.gov.tw](https://www.stat.gov.tw/News_Content.aspx?n=3911&s=236589), compiled in data/tw\_household\_by\_age\_114.csv); no official Taiwan statistics on wealth and bequests by age were found. Cross-country returns use the Jorda-Schularick-Taylor Macrohistory Database R6 (macrohistory.net, downloaded to data/jst/, the original file in Stata format); data on housing, hired-caregiver cost, immediate annuities and age of disability are in 3.16 and 3.18.

### Book and literature

- The claims of *Die with Zero* were first compiled from the [Sloww book summary](https://www.sloww.co/die-with-zero-book/); later the whole body text and notes were read in the built-in browser, and the original text prevails.
- [De Nardi, French and Jones (2010)](https://nber.org/papers/w15149).
- [Van Boven and Gilovich (2003)](https://cdn.vanderbilt.edu/vu-wp0/wp-content/uploads/sites/59/2011/05/06143905/to-do-or-to-have.pdf).
- [Hershfield et al.: The Annuity Puzzle Revisited](https://mrdrc.isr.umich.edu/publication/the-annuity-puzzle-revisited/).
- Fubon "Xin An e-Sheng immediate annuity insurance", [news example](https://udn.com/news/story/7239/9452462).

### Programs and rerunning

Core model die\_with\_zero\_model.py, annuity die\_with\_zero\_annuity.py, LTC die\_with\_zero\_ltc.py; calibration calibrate\_real.py, calibrate\_medical.py, build\_long\_returns.py; main experiments multiseed.py, convergence.py, long\_sample.py, diag\_ushape.py, diag\_cmin.py, med\_rerun.py, med\_long.py, ltc\_rerun.py, ltc\_mort\_sens.py, book\_claims\_test.py. Added later: num\_validation.py, num\_validation\_D.py (3.13), sens\_global.py (3.14), gap\_metric.py (3.15), jst\_returns.py, ltc\_age\_check.py (3.16), housing\_test.py (3.17), ltc\_cost\_check.py (3.18); the core model gained two parameters, house\_h and house\_age (default 0; old results are unaffected). How to run: `python -X utf8 -I <file name>`. Added later still: geo\_block.py, merton\_diag.py (3.20), annuity\_stress.py (3.21), safety\_net.py (3.22), sens\_global\_ce.py (3.14), plot\_lifecycle.py, plot\_nominal\_pension.py, plot\_tax\_scenarios.py, low\_noise\_rerun.py (3.23); the one-step rerun, the chapter-to-script table and the package versions are in REPRODUCE.md.

### List of assumptions

Initial wealth 0.5 times annual income, discount factor 0.98, enjoyment-capacity curve (midpoint 72, floor 0.30), memory dividend 30%, minimum living consumption 0.25, gamma (1, 2, 4), dividend yield 4%, age distribution of out-of-pocket medical cost and 3% growth, medical dispersion sigma, disability onset growth 8%, disabled mortality hazard 2 times (1 and 3 times tested), enjoyment discount for the disabled 0.5.
