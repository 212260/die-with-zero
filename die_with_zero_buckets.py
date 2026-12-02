"""
Time-bucket model (book Rule 7) (for education and research only; not investment advice).

Life is cut into "time buckets" of L years each (from age 30); each bucket holds a one-off experience that can only be done within that bucket's age window:
  - Cost K (multiple of annual income, deducted from cash on hand); experience utility bonus = mu x (L/10) x enjoyment weight (declines with age, includes the memory dividend).
  - It can be done in any year of the window, but at most once per bucket; if the window passes without it, it is missed.
  - The state resets between buckets, so the state only needs (wealth, whether this bucket's experience has been done).
  - mu = 0 means no time buckets (baseline). K and the bonus are both scaled in proportion to L, so lifetime experience totals are similar across bucket lengths.
Requires med_scale > 0 (cash-on-hand state); for "no medical cost" set med_scale to a tiny value.
Prerequisite: die_with_zero_model.py and die_with_zero_annuity.py must be in the same folder.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from die_with_zero_model import (income, enjoyment, surv, util, bequest, draw_returns, med_mean)
from die_with_zero_annuity import backstep


def bonus_at(p, a, mu, L):
    return mu * (L / 10.0) * enjoyment(p, a)


class BucketPolicy:
    def __init__(self, p, L=10, K=None, mu=1.0):
        self.p, self.L, self.mu = p, L, mu
        self.K = 0.05 * L if K is None else K
        if p.hist is not None and p.exact_hist:
            Re, Rb = p.hist[:, 0].copy(), p.hist[:, 1].copy()
        else:
            Re, Rb = draw_returns(p, p.nS, np.random.default_rng(p.solve_seed))
        Wg = p.wmax * np.linspace(0, 1, p.nW) ** 2.5; self.Wg = Wg
        nA = p.end - p.start
        z = lambda: np.zeros((nA, p.nW))
        self.c1, self.e1, self.cn, self.en, self.cb, self.eb, self.buy = z(), z(), z(), z(), z(), z(), z()
        V0n = bequest(p, Wg); V1n = V0n.copy()
        for a in range(p.end - 1, p.start - 1, -1):
            i = a - p.start
            last = ((a + 1 - p.start) % L == 0) or (a == p.end - 1)
            cont1 = V0n if last else V1n
            V1, self.c1[i], self.e1[i] = backstep(p, a, cont1, Wg, Re, Rb)
            Vn, self.cn[i], self.en[i] = backstep(p, a, V0n, Wg, Re, Rb)
            if mu > 0:
                Vb, self.cb[i], self.eb[i] = backstep(p, a, cont1, Wg, Re, Rb, care=self.K,
                                                      bonus=bonus_at(p, a, mu, L))
                self.buy[i] = (Vb > Vn + 1e-12).astype(float)
                V0 = np.where(Vb > Vn + 1e-12, Vb, Vn)
            else:
                V0 = Vn
            V0n, V1n = V0, V1
        # ages before 65 (the start) are also included in [start, end), solved in one pass above


def simulate_buckets(p, pol, n=20000, seed=1):
    rng = np.random.default_rng(seed)
    L, K, mu = pol.L, pol.K, pol.mu
    W = np.full(n, p.w0); alive = np.ones(n, bool); f = np.zeros(n, int)
    welfare = np.zeros(n); bq = np.zeros(n); exhausted = np.zeros(n, bool)
    bought_n = np.zeros(n); spent = np.zeros(n)
    nA = p.end - p.start
    C = np.full((nA, n), np.nan); WW = np.full((nA, n), np.nan)
    buys_by_age = np.zeros(nA); alive_by_age = np.zeros(nA); bucket_start_alive = {}
    for a in range(p.start, p.end):
        i = a - p.start
        if (a - p.start) % L == 0:
            bucket_start_alive[a] = alive.sum()
        Re, Rb = draw_returns(p, n, rng)
        u_death = rng.random(n); z = rng.standard_normal(n)
        buy = np.zeros(n, bool)
        if mu > 0:
            want = np.interp(W, pol.Wg, pol.buy[i]) > 0.5
            buy = alive & (f == 0) & want
        m = med_mean(p, a) * (np.exp(p.med_sigma * z - p.med_sigma ** 2 / 2) if p.med_sigma > 0 else 1.0)
        X = np.maximum(W + income(p, a) - m - K * buy, 0.0)
        cn = np.interp(X, pol.Wg, pol.cn[i]); en = np.interp(X, pol.Wg, pol.en[i])
        cb = np.interp(X, pol.Wg, pol.cb[i]); eb = np.interp(X, pol.Wg, pol.eb[i])
        c1 = np.interp(X, pol.Wg, pol.c1[i]); e1 = np.interp(X, pol.Wg, pol.e1[i])
        c = np.where(f == 1, c1, np.where(buy, cb, cn)); e = np.where(f == 1, e1, np.where(buy, eb, en))
        c = np.where(alive, np.minimum(np.maximum(c, p.cmin), np.maximum(X, p.cmin)), np.nan)
        S = np.maximum(X - np.nan_to_num(c), 0)
        Wn = S * (e * Re + (1 - e) * Rb)
        C[i] = c; WW[i] = np.where(alive, W, np.nan)
        bonus = bonus_at(p, a, mu, L)
        welfare += np.where(alive, p.beta ** i * (enjoyment(p, a) * util(p, np.nan_to_num(c, nan=1.0)) + bonus * buy), 0)
        bought_n += buy; spent += K * buy
        buys_by_age[i] = buy.sum(); alive_by_age[i] = alive.sum()
        if a >= p.retire:
            exhausted |= alive & (W < 0.05)
        dies = alive & ((u_death > surv(p, a)) | (a == p.end - 1))
        bq[dies] = Wn[dies]
        alive = alive & ~dies
        f = np.where(buy, 1, f)
        if (a + 1 - p.start) % L == 0:
            f = np.zeros(n, int)
        W = np.where(alive, Wn, 0.0)
    return dict(C=C, W=WW, welfare=welfare, bq=bq, exhausted=exhausted, bought=bought_n, spent=spent,
                buys_by_age=buys_by_age, alive_by_age=alive_by_age, bucket_start_alive=bucket_start_alive)
