"""
Labor supply (book Rules 6 and 8: health, free time, money; the net-worth peak is a date). For education and research only; not investment advice.

There are three work states each year: 0 full-time, 1 part-time, 2 retired; movement is only toward retirement (full-time -> part-time -> retired, no going back).
  - Full-time: income 1.0; part-time: income part (default 0.5); retired: no work income.
  - From 65 there is also a retirement pension (independent of whether one keeps working); retirement is compulsory from 70; before age `earliest` only full-time is possible.
  - Free time: enjoyment capacity is multiplied by (1 - lam) when full-time, (1 - lam/2) when part-time, 1 when retired. lam is an assumption (the book stresses that time is one of three elements but gives no number).
  - Compare "flexible" (choose each year) with "fixed retirement at 65" (with the same free-time cost lam, so that welfare is comparable).
State = (wealth, work state); requires med_scale > 0 (cash-on-hand state).
Prerequisite: die_with_zero_model.py and die_with_zero_annuity.py must be in the same folder.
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
    """Target income = work income + (after 65) pension; backstep already includes income(p,a), so give the difference here"""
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
        """Each person (current state s, wealth W) chooses this year's activity k"""
        i = a - self.p.start
        A = self.A(a)
        best = np.full(len(W), -np.inf); kk = s.copy()
        for k in A:
            q = np.interp(W, self.Wg, np.where(np.isfinite(self.Q[k, i]), self.Q[k, i], -1e18))
            ok = (k >= s)
            upd = ok & (q > best)
            best = np.where(upd, q, best); kk = np.where(upd, k, kk)
        # when no feasible activity is found (e.g. transition under the fixed mode), keep the current state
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
