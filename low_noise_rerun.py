"""Low-noise rerun of the nominal-pension and tax scenarios: solver uses nS=500 return scenarios (default 120) and 5 seeds;
every scenario is solved/simulated under the same seeds, so gaps to the baseline are PAIRED differences (same seed), which cancel
most shared noise. Reports baseline mean ± seed sd, then each scenario's paired gap as mean ± standard error (sd/sqrt(n)) and the t-ratio.
Tax rates and 2% inflation are illustrative assumptions, not Taiwan's actual tax schedule or an official forecast.
For education and research only; not investment advice.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from multiprocessing import Pool
from die_with_zero_model import Params, DPPolicy, simulate

NS, SEEDS = 500, range(5)
SCEN = {"基準": {}, "名目年金 2%": dict(pension_infl=0.02), "薪資稅 10%": dict(tax_work=0.10),
        "薪資稅10%+獲利稅10%": dict(tax_work=0.10, tax_gain=0.10)}
METRICS = {"65歲資產": lambda r, p: np.nanmedian(r["W"][65 - p.start]),
           "50歲消費": lambda r, p: np.nanmedian(r["C"][50 - p.start]),
           "65歲消費": lambda r, p: np.nanmedian(r["C"][65 - p.start]),
           "80歲消費": lambda r, p: np.nanmedian(r["C"][80 - p.start]),
           "90歲消費": lambda r, p: np.nanmedian(r["C"][90 - p.start]),
           "總消費": lambda r, p: np.nanmedian(np.nansum(r["C"], axis=0))}

def job(args):
    k, s = args
    p = Params(nS=NS, solve_seed=s, **SCEN[k])
    r = simulate(p, DPPolicy(p, "A"), seed=s + 1)
    return k, s, {m: float(f(r, p)) for m, f in METRICS.items()}

if __name__ == "__main__":
    with Pool(10) as pool:
        out = pool.map(job, [(k, s) for k in SCEN for s in SEEDS])
    V = {k: {m: np.array([o[2][m] for o in out if o[0] == k]) for m in METRICS} for k in SCEN}   # ordered by seed
    print(f"== 基準：{len(SEEDS)} 組種子均值 ± 種子標準差（nS={NS}，單位：稅前年收入）==")
    print("".join(f"{m:>14}" for m in METRICS))
    print("".join(f"{V['基準'][m].mean():7.2f}±{V['基準'][m].std(ddof=1):4.2f} " for m in METRICS))
    print("\n== 各情境相對基準的配對差距：均值 ± 標準誤（t = 均值/標準誤，|t|>3 才視為非雜訊）==")
    print(f"{'情境':<22}" + "".join(f"{m:>20}" for m in METRICS))
    n = len(SEEDS)
    for k in list(SCEN)[1:]:
        cells = []
        for m in METRICS:
            d = V[k][m] - V["基準"][m]
            se = d.std(ddof=1) / np.sqrt(n)
            cells.append(f"{d.mean():+6.2f}±{se:4.2f}(t={d.mean() / max(se, 1e-9):+5.1f})")
        print(f"{k:<22}" + "".join(f"{c:>20}" for c in cells))
