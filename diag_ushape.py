"""Diagnosis: why the depletion rate is U-shaped in the annuity replacement rate. For education and research only; not investment advice.
Exact solve (22-year sample), equity shifted to 5% (the raw 12.77% is also shown).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
from die_with_zero_model import DPPolicy, simulate
from test_gamma_health import setup

PENS = (0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.7)


def job(a):
    target, pen = a
    p = replace(setup(target), pension=pen, exact_hist=True)
    r = simulate(p, DPPolicy(p, "dp"), seed=100)
    W, C = r["W"], r["C"]; i65 = p.retire - p.start
    alive = ~np.isnan(C)
    ret = np.arange(p.start, p.end) >= p.retire
    low = (W < 0.05) & alive & ret[:, None]
    ever = low.any(0)
    first = np.where(ever, low.argmax(0) + p.start, 999)
    out = dict(pen=pen, target=target, ex=float(ever.mean()),
               W65_med=float(np.nanmedian(W[i65])), W65_p10=float(np.nanpercentile(W[i65], 10)),
               ex65=float(((W[i65] < 0.05) & alive[i65]).mean()),
               ex_le75=float((first <= 75).mean()), ex_le85=float((first <= 85).mean()), ex_le90=float((first <= 90).mean()),
               sav=float(np.nanmean(C[:i65][5:25])), cret_med=float(np.nanmedian(C[i65:][:10])),
               wmax_med=float(np.nanmedian(np.nanmax(W[:i65 + 1], 0))))
    # among the depleted: is consumption forced down to the minimum living level when they run out
    cmin_hit = []
    for k in np.where(ever)[0][:3000]:
        t = int(first[k]) - p.start
        cmin_hit.append(C[t, k] <= p.cmin + 1e-6)
    out["forced"] = float(np.mean(cmin_hit)) if cmin_hit else float("nan")
    out["wealth_ratio_85"] = float(np.nanmedian(W[85 - p.start]))
    return out


def main():
    tasks = [(t, pen) for t in (0.05, None) for pen in PENS]
    # None -> raw sample mean: use setup(mean)
    import calibrate_real as cr
    eqm = float(np.mean([x[1] for x in cr.build_returns()]))
    tasks = [(0.05 if t else eqm, pen) for t in (True, False) for pen in PENS]
    with ProcessPoolExecutor(max_workers=5) as ex:
        res = list(ex.map(job, tasks))
    for t in (0.05, eqm):
        print(f"\n== 股票平均 {t:.2%} ==")
        print("替代率 | 耗盡率 | 65歲就耗盡 | 75歲前 | 85歲前 | 90歲前 | W65中位 | W65 P10 | 工作期平均消費 | 退休前10年消費中位 | 被迫貼最低消費者占比")
        for r in [x for x in res if abs(x['target'] - t) < 1e-9]:
            print(f" {r['pen']:.2f}  | {r['ex']:5.1%} | {r['ex65']:5.1%} | {r['ex_le75']:5.1%} | {r['ex_le85']:5.1%} | {r['ex_le90']:5.1%} | "
                  f"{r['W65_med']:6.2f} | {r['W65_p10']:6.2f} | {r['sav']:5.2f} | {r['cret_med']:5.2f} | {r['forced']:5.1%}")


if __name__ == "__main__":
    main()
