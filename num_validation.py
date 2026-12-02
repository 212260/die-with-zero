"""
Numerical validation (the committee's first set of suggestions). Exact solve, 22-year sample, official average medical cost, gamma=1, equity shifted to 5%. For education and research only; not investment advice.
  A. Grid convergence: after refining the wealth points, consumption grid and wmax, do the depletion rate, welfare gap and median wealth at 65 change? (criterion: depletion rate changes by < 0.3 percentage points).
  B. Comparison with the Merton analytic solution: no income, no mortality, no medical cost, CRRA, lognormal returns; optimal equity share = argmax E[(R_p)^(1-gamma)],
     consumption-to-wealth ratio = 1/a_t, a_T = 1, a_t = 1 + (beta E[R^(1-gamma)])^(1/gamma) a_(t+1).
  C. Stability across seeds: 20 simulation seeds; mean and 95% confidence interval of the paired (common random numbers) differences.
  D. Solve/simulate consistency: Gauss-Hermite points 5, 7, 9 for medical shocks; simulate with continuous lognormal or discrete points (sigma=1).
  E. Regression check: with the new features switched off, the old results should be reproduced.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
import die_with_zero_model as M
import calibrate_medical as cm
import long_sample as ls


def base(**kw):
    p = ls.make("短22年(2004-2025)", "0.05")
    m = cm.med_params(p.surv_table)
    kw.setdefault("med_sigma", 0.0)
    return replace(p, med_scale=m["med_scale"], med_work=m["med_work"], med_k=m["med_k"], **kw)


def job_grid(a):
    nW, nC, wmax = a
    p = base(nW=nW, nC=nC, wmax=wmax)
    pol = M.DPPolicy(p, "dp"); v = []
    for s in (100, 101):
        r = M.simulate(p, pol, seed=s); q = M.simulate(p, M.RuleOfThumb(p), seed=s)
        v.append((r["exhausted"].mean(), q["exhausted"].mean(), r["welfare"].mean() - q["welfare"].mean(),
                  np.nanmedian(r["W"][65 - p.start]), np.nanmedian(r["C"][85 - p.start])))
    return a, np.mean(v, 0)


def merton(gamma=2.0, nS=3000):
    e_grid = tuple(np.round(np.linspace(0, 1, 21), 3))
    p = M.Params(start=50, end=60, w0=20.0, income=0.0, pension=0.0, retire=60, cmin=1e-4, beta=1.0, A=0.0, gamma=gamma, b=0.0,
                 memory=0.0, health_floor=1.0, health_mid=72.0, mort_mode=1000.0, mu_e=0.06, sd_e=0.17, mu_b=0.01, sd_b=0.0,
                 corr=0.0, nW=160, wmax=80.0, nC=200, nS=nS, e_grid=e_grid, solve_seed=0)
    pol = M.DPPolicy(p, "dp")
    rng = np.random.default_rng(123)
    Re, Rb = M.draw_returns(p, 2_000_000, rng)
    shares = np.linspace(0, 1, 201)
    obj = [np.mean((s_ * Re + (1 - s_) * Rb) ** (1 - gamma)) / (1 - gamma) for s_ in shares]
    s_star = float(shares[int(np.argmax(obj))])
    Re_s, Rb_s = M.draw_returns(p, p.nS, np.random.default_rng(p.solve_seed))
    obj_s = [np.mean((s_ * Re_s + (1 - s_) * Rb_s) ** (1 - gamma)) / (1 - gamma) for s_ in shares]
    s_same = float(shares[int(np.argmax(obj_s))])
    print(f"  （用求解器同一組 {p.nS} 個抽樣算出的最佳股票比重 = {s_same:.2f}；200 萬抽樣的解析值 = {s_star:.2f}）")
    # consumption-to-wealth ratio (analytic): a_T=1; a_t = 1 + psi a_{t+1}, psi = (beta E[R_p^(1-gamma)])^(1/gamma)
    Rp = s_star * Re + (1 - s_star) * Rb
    psi = (np.mean(Rp ** (1 - gamma))) ** (1 / gamma)
    out = []
    for age in (51, 54, 57):
        steps = (59 - age)
        a_t = 1.0
        for _ in range(steps):
            a_t = 1.0 + psi * a_t
        i = age - p.start
        W = 20.0
        c_dp = float(np.interp(W, pol.Wg, pol.cpol[i])); e_dp = float(np.interp(W, pol.Wg, pol.epol[i]))
        out.append((age, e_dp, c_dp / W, 1.0 / a_t))
    return s_star, out


def job_seed(s):
    p = base()
    return s


def seeds_test(n=20):
    p = base(); pol = M.DPPolicy(p, "dp")
    d_ex, d_w, ex_dp, ex_rule = [], [], [], []
    for s in range(200, 200 + n):
        r = M.simulate(p, pol, seed=s); q = M.simulate(p, M.RuleOfThumb(p), seed=s)
        ex_dp.append(r["exhausted"].mean()); ex_rule.append(q["exhausted"].mean())
        d_ex.append(ex_dp[-1] - ex_rule[-1]); d_w.append(r["welfare"].mean() - q["welfare"].mean())
    f = lambda x: (np.mean(x), np.std(x, ddof=1) / np.sqrt(len(x)), np.mean(x) - 1.96 * np.std(x, ddof=1) / np.sqrt(len(x)),
                   np.mean(x) + 1.96 * np.std(x, ddof=1) / np.sqrt(len(x)))
    return f(ex_dp), f(ex_rule), f(d_ex), f(d_w)


def job_cons(a):
    n_gh, disc = a
    p = base(med_sigma=1.0, med_n=n_gh, med_discrete_sim=disc)
    pol = M.DPPolicy(p, "dp"); v = []
    for s in (100, 101, 102):
        r = M.simulate(p, pol, seed=s); v.append((r["exhausted"].mean(), r["welfare"].mean()))
    return a, np.mean(v, 0)


def main():
    print("== A. 網格收斂（基準 nW=160、nC=60、wmax=80）==")
    cfgs = [(160, 60, 80.0), (320, 60, 80.0), (160, 120, 80.0), (160, 60, 160.0), (320, 120, 80.0), (320, 120, 160.0), (640, 60, 80.0)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job_grid, cfgs))
    b = res[0][1]
    for a, v in res:
        print(f"  nW={a[0]:>3} nC={a[1]:>3} wmax={a[2]:>5.0f}: DP 耗盡率 {v[0]:.2%} ({(v[0]-b[0])*100:+.2f}pp) | 4%法則 {v[1]:.2%} | 福利差 {v[2]:+.3f} | "
              f"65歲財富中位 {v[3]:.3f} | 85歲消費中位 {v[4]:.3f}")
    print("\n== B. Merton 解析解對照（gamma=2）==")
    s_star, rows = merton(2.0)
    print(f"  解析最佳股票比重 {s_star:.2f}")
    for age, e_dp, c_dp, c_an in rows:
        print(f"  年齡 {age}: DP 股票比重 {e_dp:.2f}（差 {e_dp-s_star:+.2f}） | DP 消費財富比 {c_dp:.4f} vs 解析 {c_an:.4f}（絕對差 {c_dp-c_an:+.4f}，相對 {(c_dp/c_an-1):+.1%}）")
    print("\n== C. 跨種子穩定性（20 組模擬種子，成對）==")
    ex_dp, ex_rule, d_ex, d_w = seeds_test(20)
    fmt = lambda t, pct=True: (f"{t[0]:.2%}（SE {t[1]*100:.2f}pp，95%CI {t[2]:.2%}–{t[3]:.2%}）" if pct else f"{t[0]:+.3f}（SE {t[1]:.3f}，95%CI {t[2]:+.3f}–{t[3]:+.3f}）")
    print("  剩零耗盡率", fmt(ex_dp)); print("  4% 法則耗盡率", fmt(ex_rule)); print("  耗盡率差（DP−4%）", fmt(d_ex)); print("  福利差（DP−4%）", fmt(d_w, False))
    print("\n== D. 求解／模擬一致性（sigma=1 醫療衝擊）==")
    cs = [(5, False), (5, True), (7, False), (7, True), (9, False), (9, True)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        rr = list(ex.map(job_cons, cs))
    b0 = rr[0][1]
    for a, v in rr:
        print(f"  GH {a[0]} 點、模擬{'離散' if a[1] else '連續'}: 耗盡率 {v[0]:.2%}（對 GH5 連續 {(v[0]-b0[0])*100:+.2f}pp） | 福利 {v[1]:.3f}")
    print("\n== E. 回歸檢查 ==")
    p = base(); r = M.simulate(p, M.DPPolicy(p, "dp"), seed=100)
    print(f"  官方平均醫療、精確求解：耗盡率 {r['exhausted'].mean():.2%}（舊結果 61.97%）")
    p0 = ls.make("短22年(2004-2025)", "0.05"); r0 = M.simulate(p0, M.DPPolicy(p0, "dp"), seed=100)
    print(f"  無醫療：耗盡率 {r0['exhausted'].mean():.2%}（舊結果約 51.4%）")


if __name__ == "__main__":
    main()
