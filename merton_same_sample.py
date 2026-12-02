"""Merton diagnosis supplement: the single-period optimal equity share (gamma=2) on the same sample the solver uses (solve_seed=0, nS sets of returns).
The "optimal share on the same sample" column printed by merton_diag.py had a sign error (for gamma>1 one should take argmin E[R^(1-gamma)], i.e. argmax E[R^(1-gamma)]/(1-gamma)) and was all 0.000;
this script only computes that column (no DP solve; finishes in seconds). For education and research."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import die_with_zero_model as M

gamma = 2.0
sh = np.linspace(0, 1, 1001)
for nS in (3000, 20000):
    p = M.Params(start=50, end=60, w0=20.0, income=0.0, pension=0.0, retire=60, cmin=1e-4, beta=1.0, A=0.0, gamma=gamma, b=0.0,
                 memory=0.0, health_floor=1.0, mort_mode=1000.0, mu_e=0.06, sd_e=0.17, mu_b=0.01, sd_b=0.0, corr=0.0,
                 nS=nS, solve_seed=0)
    Re, Rb = M.draw_returns(p, p.nS, np.random.default_rng(p.solve_seed))
    obj = [np.mean((s * Re + (1 - s) * Rb) ** (1 - gamma)) / (1 - gamma) for s in sh]
    print(f"求解抽樣 nS={nS:>5}: 同一抽樣的單期最佳股票比重 {sh[int(np.argmax(obj))]:.3f}（解析值 0.96）")
