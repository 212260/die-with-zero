"""Diagnosis of the equity-share gap versus the Merton benchmark (for education and research only; not investment advice).
Section B of num_validation.py: DP equity share 0.85, analytic value 0.96. Check the cause: the equity-share grid (e_grid, 21 points), the number of solve samples nS, interpolation.
No income, no mortality, no medical cost, CRRA gamma=2, lognormal returns."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import die_with_zero_model as M


def run(a):
    ne, nS, nW, nC = a
    gamma = 2.0
    e_grid = tuple(np.round(np.linspace(0, 1, ne), 4))
    p = M.Params(start=50, end=60, w0=20.0, income=0.0, pension=0.0, retire=60, cmin=1e-4, beta=1.0, A=0.0, gamma=gamma, b=0.0,
                 memory=0.0, health_floor=1.0, health_mid=72.0, mort_mode=1000.0, mu_e=0.06, sd_e=0.17, mu_b=0.01, sd_b=0.0,
                 corr=0.0, nW=nW, wmax=80.0, nC=nC, nS=nS, e_grid=e_grid, solve_seed=0)
    pol = M.DPPolicy(p, "dp")
    Re, Rb = M.draw_returns(p, p.nS, np.random.default_rng(p.solve_seed))
    sh = np.linspace(0, 1, 1001)
    s_same = float(sh[int(np.argmax([np.mean((s * Re + (1 - s) * Rb) ** (1 - gamma)) / (1 - gamma) for s in sh]))])
    e51 = float(np.interp(20.0, pol.Wg, pol.epol[1]))
    e57 = float(np.interp(20.0, pol.Wg, pol.epol[7]))
    return a, s_same, e51, e57


if __name__ == "__main__":
    tasks = [(21, 3000, 160, 200), (101, 3000, 160, 200), (21, 20000, 160, 200), (101, 20000, 160, 200)]  # the fifth configuration (101, 20000, 320, 400) needs about 19 GiB of memory and would fail or tie up memory for a long time, so it was removed
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs = [(a, ex.submit(run, a)) for a in tasks]
        for a, f in futs:
            try:
                _a, s, e51, e57 = f.result()
            except MemoryError as e:
                print(f"  e_grid {a[0]:>3} 點、求解抽樣 nS={a[1]:>5}、nW={a[2]}、nC={a[3]}: 記憶體不足，未完成（{type(e).__name__}）")
                continue
            print(f"  e_grid {a[0]:>3} 點、求解抽樣 nS={a[1]:>5}、nW={a[2]}、nC={a[3]}: 同一抽樣的最佳比重 {s:.3f}｜DP 51 歲 {e51:.3f}｜57 歲 {e57:.3f}（解析 0.96）")
