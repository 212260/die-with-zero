"""
勞動供給（書中規則 6、8：健康、自由時間、金錢；淨資產高峰是日期）。教育／研究用途，不構成投資建議。

每年的工作狀態有三種：0 全職、1 半職、2 退休；只能往退休的方向走（全職 -> 半職 -> 退休，不能回頭）。
  - 全職：收入 1.0；半職：收入 part（預設 0.5）；退休：沒有工作收入。
  - 65 歲起另有退休年金 pension（與是否繼續工作無關）；70 歲起強制退休；earliest 歲以前只能全職。
  - 自由時間：全職時享受能力乘 (1 - lam)，半職乘 (1 - lam/2)，退休乘 1。lam 是假設（書強調時間是三個要素之一，但沒給數字）。
  - 比較「彈性」（每年可選）與「固定 65 歲退休」（同樣有 lam 的自由時間代價，福利才可比）。
狀態 = (財富, 工作狀態)；需要 med_scale > 0（手頭現金狀態）。
先決條件：die_with_zero_model.py、die_with_zero_annuity.py 放在同一資料夾。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from die_with_zero_model import (income, enjoyment, surv, util, bequest, draw_returns, med_mean)
from die_with_zero_annuity import backstep


def earnings(k, part):
    return (1.0, part, 0.0)[k]


def phi(k, lam):
    return (1.0 - lam, 1.0 - lam / 2.0, 1.0)[k]


def extra_income(p, a, k, part):
    """目標收入 = 工作收入 + （65 歲後）年金；backstep 內部已含 income(p,a)，這裡給差額"""
    target = earnings(k, part) + (p.pension if a >= p.retire else 0.0)
    return target - income(p, a)


def allowed(a, mode, earliest, p):
    if mode == "fixed":
        return (0,) if a < p.retire else (2,)
    if a < earliest:
        return (0,)
    if a >= 70:
        return (2,)
    return (0, 1, 2)


class LaborPolicy:
    def __init__(self, p, lam=0.3, mode="flex", part=0.5, earliest=40):
        self.p, self.lam, self.mode, self.part, self.earliest = p, lam, mode, part, earliest
        if p.hist is not None and p.exact_hist:
            Re, Rb = p.hist[:, 0].copy(), p.hist[:, 1].copy()
        else:
            Re, Rb = draw_returns(p, p.nS, np.random.default_rng(p.solve_seed))
        Wg = p.wmax * np.linspace(0, 1, p.nW) ** 2.5; self.Wg = Wg
        nA = p.end - p.start
        self.Q = np.full((3, nA, p.nW), -np.inf)
        self.c = np.zeros((3, nA, p.nW)); self.e = np.zeros((3, nA, p.nW))
        Vn = [bequest(p, Wg).copy() for _ in range(3)]
        for a in range(p.end - 1, p.start - 1, -1):
            i = a - p.start
            A = allowed(a, mode, earliest, p)
            for k in A:
                Qk, self.c[k, i], self.e[k, i] = backstep(p, a, Vn[k], Wg, Re, Rb,
                                                          extra=extra_income(p, a, k, part), enj=phi(k, lam))
                self.Q[k, i] = Qk
            newV = []
            for s in range(3):
                feas = [k for k in A if k >= s] or [s]
                if feas == [s] and s not in A:
                    newV.append(Vn[s]); continue
                newV.append(np.max([self.Q[k, i] for k in feas], axis=0))
            Vn = newV
        self.A = lambda a: allowed(a, mode, earliest, p)

    def choose(self, a, s, W):
        """各人（目前狀態 s、財富 W）選今年的活動 k"""
        i = a - self.p.start
        A = self.A(a)
        best = np.full(len(W), -np.inf); kk = s.copy()
        for k in A:
            q = np.interp(W, self.Wg, np.where(np.isfinite(self.Q[k, i]), self.Q[k, i], -1e18))
            ok = (k >= s)
            upd = ok & (q > best)
            best = np.where(upd, q, best); kk = np.where(upd, k, kk)
        # 找不到可行活動時（例如固定模式的過渡）維持原狀態
        return kk


def simulate_labor(p, pol, n=20000, seed=1):
    rng = np.random.default_rng(seed)
    W = np.full(n, p.w0); alive = np.ones(n, bool); s = np.zeros(n, int)
    welfare = np.zeros(n); bq = np.zeros(n); exhausted = np.zeros(n, bool)
    nA = p.end - p.start
    C = np.full((nA, n), np.nan); WW = np.full((nA, n), np.nan); K = np.full((nA, n), -1)
    for a in range(p.start, p.end):
        i = a - p.start
        Re, Rb = draw_returns(p, n, rng)
        u_death = rng.random(n); z = rng.standard_normal(n)
        k = pol.choose(a, s, W)
        inc_extra = np.array([extra_income(p, a, kk, pol.part) for kk in (0, 1, 2)])[k]
        m = med_mean(p, a) * (np.exp(p.med_sigma * z - p.med_sigma ** 2 / 2) if p.med_sigma > 0 else 1.0)
        X = np.maximum(W + income(p, a) + inc_extra - m, 0.0)
        c = np.zeros(n); e = np.zeros(n)
        for kk in (0, 1, 2):
            msk = k == kk
            if msk.any():
                c[msk] = np.interp(X[msk], pol.Wg, pol.c[kk, i]); e[msk] = np.interp(X[msk], pol.Wg, pol.e[kk, i])
        c = np.where(alive, np.minimum(np.maximum(c, p.cmin), np.maximum(X, p.cmin)), np.nan)
        S = np.maximum(X - np.nan_to_num(c), 0)
        Wn = S * (e * Re + (1 - e) * Rb)
        C[i] = c; WW[i] = np.where(alive, W, np.nan); K[i] = np.where(alive, k, -1)
        ph = np.array([phi(kk, pol.lam) for kk in (0, 1, 2)])[k]
        welfare += np.where(alive, p.beta ** i * enjoyment(p, a) * ph * util(p, np.nan_to_num(c, nan=1.0)), 0)
        if a >= p.retire:
            exhausted |= alive & (W < 0.05)
        dies = alive & ((u_death > surv(p, a)) | (a == p.end - 1))
        bq[dies] = Wn[dies]
        alive = alive & ~dies
        s = np.where(alive, k, s)
        W = np.where(alive, Wn, 0.0)
    return dict(C=C, W=WW, K=K, welfare=welfare, bq=bq, exhausted=exhausted)
