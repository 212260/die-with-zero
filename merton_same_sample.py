"""Merton 診斷補充：求解器用的同一組抽樣（solve_seed=0、nS 組報酬）下，單期最佳股票比重（gamma=2）。
merton_diag.py 原本印的「同一抽樣的最佳比重」欄有符號錯誤（gamma>1 時應取 argmin E[R^(1-gamma)]，即 argmax E[R^(1-gamma)]/(1-gamma)），全為 0.000；
這支腳本只算這一欄（不解 DP，數秒完成）。教育／研究用途。"""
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
