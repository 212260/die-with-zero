"""C1 restated: under global sensitivity, the equivalent-annual-consumption gap between die-with-zero and the "benchmark rule optimized under the same utility" (for education and research only; not investment advice).
The original C1, "die-with-zero welfare > 4% rule", is internal consistency of the model when the DP maximizes its own utility (no rule can beat the optimal policy), so holding in 100% of draws carries no information.
Instead: the factor (1+CE) by which the benchmark's annual consumption must be multiplied to catch up with die-with-zero's lifetime utility (CE, same as baseline_check.py); benchmark = the best fixed rule and the best amortization rule within that draw.
Draws and parameter ranges as in sens_global.py (Latin hypercube, seed 2026, N=150, 22-year sample, official average medical multiplier).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import die_with_zero_model as M
import baseline_check as bc
import sens_global as sg

SEED = 100


def job(a):
    idx, x = a
    out = dict(idx=idx)
    try:
        p = sg.build(x)
        r_dp = M.simulate(p, M.DPPolicy(p, "dp"), seed=SEED)
        r4 = M.simulate(p, M.RuleOfThumb(p), seed=SEED)
        bf = None
        for w in (0.03, 0.04, 0.06, 0.08):
            for e in (0.6, 1.0):
                rr = M.simulate(p, bc.FixedRule(p, w, e), seed=SEED)
                if bf is None or rr["welfare"].mean() > bf[0]:
                    bf = (rr["welfare"].mean(), rr)
        ba = None
        for e in (0.4, 0.6, 0.8, 1.0):
            rr = M.simulate(p, bc.Amort(p, e), seed=SEED)
            if ba is None or rr["welfare"].mean() > ba[0]:
                ba = (rr["welfare"].mean(), rr)
        out["ce4"] = bc.ce_gain(p, r_dp, r4)
        out["cef"] = bc.ce_gain(p, r_dp, bf[1])
        out["cea"] = bc.ce_gain(p, r_dp, ba[1])
        out["ok"] = True
    except Exception as e:
        out["ok"] = False; out["err"] = repr(e)
    return out


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    X = sg.lhs(N, len(sg.NAMES), seed=2026)
    with ProcessPoolExecutor(max_workers=5) as ex:
        rows = list(ex.map(job, list(enumerate(X)), chunksize=1))
    good = [r for r in rows if r.get("ok")]
    print(f"樣本 {N}，成功 {len(good)}")
    idx = np.array([r["idx"] for r in good]); Xg = X[idx]
    D = {"4% 法則": np.array([r["ce4"] for r in good]),
         "最佳固定規則": np.array([r["cef"] for r in good]),
         "最佳攤提式": np.array([r["cea"] for r in good])}
    print("\n== 剩零對各基準的等價年消費差 CE（基準每年消費需乘 (1+CE) 才追上剩零）==")
    for k, v in D.items():
        print(f"  {k}: 中位數 {np.median(v):+.1%}、最小 {v.min():+.1%}、最大 {v.max():+.1%}；CE>0 {np.mean(v > 0):.0%}、CE>=1% {np.mean(v >= 0.01):.0%}、CE>=3% {np.mean(v >= 0.03):.0%}、CE>=5% {np.mean(v >= 0.05):.0%}（上限 500%：{int((v >= 4.99).sum())} 組觸頂）")
    both = np.minimum(D["最佳固定規則"], D["最佳攤提式"])
    print(f"  對『兩種最佳化基準中較強者』: 中位數 {np.median(both):+.1%}；CE>0 {np.mean(both > 0):.0%}、CE>=1% {np.mean(both >= 0.01):.0%}、CE>=3% {np.mean(both >= 0.03):.0%}、CE>=5% {np.mean(both >= 0.05):.0%}")
    print("\n== 各參數與 CE（較強基準）的 Spearman 相關 ==")
    for j, nm in enumerate(sg.NAMES):
        print(f"  {nm:<9}: {sg.spearman(Xg[:, j], both):+.2f}")
    print("\n== CE（較強基準）依參數三分位的中位數（低／中／高）；只列三分位中位數差 >= 2 個百分點者 ==")
    for j, nm in enumerate(sg.NAMES):
        q1, q2 = np.quantile(Xg[:, j], [1 / 3, 2 / 3])
        ms = [Xg[:, j] <= q1, (Xg[:, j] > q1) & (Xg[:, j] <= q2), Xg[:, j] > q2]
        med = [float(np.median(both[m_])) for m_ in ms]
        if max(med) - min(med) >= 0.02:
            print(f"  {nm:<9}: {med[0]:+.1%} / {med[1]:+.1%} / {med[2]:+.1%}")
    for r in rows:
        if not r.get("ok"):
            print("失敗樣本", r["idx"], r.get("err"))


if __name__ == "__main__":
    main()
