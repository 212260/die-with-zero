"""
Long-term-care (LTC) disability scenario (for education and research only; not investment advice).

In addition to out-of-pocket medical costs, from age 65 there is an annual probability of entering a 'disabled' state:
  - Disability is permanent; each year the care cost ltc_cost is paid (deducted from cash on hand); the mortality hazard is multiplied by ltc_mort; enjoyment capacity is multiplied by ltc_qol.
  - Onset probability h(a) = ltc_h0 * exp(ltc_k * (a-65)); ltc_h0 is calibrated by calibrate_ltc to the official disability rate at age 65+.
  - Everyone is assumed healthy at 65. There is no disability during working life.
State is (wealth, disabled or not); the retirement period is solved once per annuity payment level. Requires med_scale > 0 (uses the cash-on-hand state).
Prerequisite: die_with_zero_model.py and die_with_zero_annuity.py must be in the same folder.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dataclasses import replace
import numpy as np
from die_with_zero_model import (Params, income, enjoyment, surv, util, bequest, draw_returns,
                                 med_mean, RuleOfThumb)
from die_with_zero_annuity import backstep, annuity_factor, G_GRID, ALPHAS


def ltc_h(p, a):
    return 0.0 if a < p.retire else float(min(p.ltc_h0 * np.exp(p.ltc_k * (a - p.retire)), 0.6))


def annuity_factor_ltc(p, load):
    """Annuity price factor in the LTC scenario: fair price computed from the actual survival of a cohort that is fully healthy at 65 (including the higher mortality of the disabled).
    Fixed 2026-11-30: previously used healthy-person mortality (annuity_factor), overstating the fair price by about 6.5%."""
    mb = float(p.hist[:, 1].mean() - 1) if getattr(p, "hist", None) is not None else p.mu_b
    h, d, F = 1.0, 0.0, 0.0
    for k, a in enumerate(range(p.retire, p.end)):
        F += (h + d) / (1 + mb) ** k
        s0 = surv(p, a); s1 = s0 ** p.ltc_mort; hz = ltc_h(p, a)
        h, d = h * s0 * (1 - hz), d * s1 + h * s0 * hz
    return F * (1 + load)


def cohort_prevalence(p):
    """Cohort fully healthy at 65: survivor-weighted average disability rate at 65+, disability rate by age group, and average disability years per person"""
    h0, d0 = 1.0, 0.0
    rows = []
    for a in range(p.retire, p.end):
        s0 = surv(p, a); s1 = s0 ** p.ltc_mort
        rows.append((a, h0, d0))
        h = ltc_h(p, a)
        h0, d0 = h0 * s0 * (1 - h), d0 * s1 + h0 * s0 * h
    tot = sum(r[1] + r[2] for r in rows); dis = sum(r[2] for r in rows)

    def grp(lo, hi):
        rr = [r for r in rows if lo <= r[0] <= hi]
        t = sum(r[1] + r[2] for r in rr)
        return sum(r[2] for r in rr) / t if t > 0 else float("nan")
    return dis / tot, {"65-74": grp(65, 74), "75-84": grp(75, 84), "85+": grp(85, 99)}, dis


def calibrate_ltc(p, target=0.1647):
    lo, hi = 1e-6, 0.3
    for _ in range(60):
        mid = (lo + hi) / 2
        pr, _, _ = cohort_prevalence(replace(p, ltc_h0=mid))
        lo, hi = (mid, hi) if pr < target else (lo, mid)
    return (lo + hi) / 2


def solve_ltc(p, g, Re, Rb, Wg):
    nR = p.end - p.retire
    V0 = bequest(p, Wg); V1 = V0.copy()
    c = np.zeros((2, nR, p.nW)); e = np.zeros((2, nR, p.nW))
    for a in range(p.end - 1, p.retire - 1, -1):
        s0 = surv(p, a); s1 = s0 ** p.ltc_mort; h = ltc_h(p, a)
        Vn1, c[1, a - p.retire], e[1, a - p.retire] = backstep(p, a, V1, Wg, Re, Rb, extra=g, s=s1,
                                                               enj=p.ltc_qol, care=p.ltc_cost)
        Vn0, c[0, a - p.retire], e[0, a - p.retire] = backstep(p, a, (1 - h) * V0 + h * V1, Wg, Re, Rb,
                                                               extra=g, s=s0)
        V0, V1 = Vn0, Vn1
    return V0, c, e


class LTCPolicy:
    """load=None: no annuity can be bought; load=number: an annuity can be bought at 65 with that loading"""
    def __init__(self, p, load=None):
        self.p, self.load = p, load
        if p.hist is not None and p.exact_hist:
            Re, Rb = p.hist[:, 0].copy(), p.hist[:, 1].copy()
        else:
            Re, Rb = draw_returns(p, p.nS, np.random.default_rng(p.solve_seed))
        Wg = p.wmax * np.linspace(0, 1, p.nW) ** 2.5; self.Wg = Wg
        self.gs = np.array([0.0]) if load is None else G_GRID
        self.V0s, self.cs, self.es = [], [], []
        for g in self.gs:
            V0, c, e = solve_ltc(p, g, Re, Rb, Wg)
            self.V0s.append(V0); self.cs.append(c); self.es.append(e)
        self.F = annuity_factor_ltc(p, load) if load is not None else 1.0
        if load is None:
            self.alpha = np.zeros(p.nW); Vann = self.V0s[0]
        else:
            best = np.full(p.nW, -np.inf); self.alpha = np.zeros(p.nW); n = np.arange(p.nW)
            for al in ALPHAS:
                g = al * Wg / self.F; Wr = (1 - al) * Wg
                Vg = np.array([np.interp(Wr, Wg, self.V0s[i]) for i in range(len(self.gs))])
                j = np.clip(np.searchsorted(self.gs, g) - 1, 0, len(self.gs) - 2)
                t = np.clip((g - self.gs[j]) / (self.gs[j + 1] - self.gs[j]), 0, 1)
                v = (1 - t) * Vg[j, n] + t * Vg[j + 1, n]
                upd = v > best + 1e-12
                best = np.where(upd, v, best); self.alpha = np.where(upd, al, self.alpha)
            Vann = best
        nA = p.retire - p.start
        self.cw = np.zeros((nA, p.nW)); self.ew = np.zeros((nA, p.nW)); V = Vann
        for a in range(p.retire - 1, p.start - 1, -1):
            V, self.cw[a - p.start], self.ew[a - p.start] = backstep(p, a, V, Wg, Re, Rb)

    def act_work(self, a, X):
        i = a - self.p.start
        return np.interp(X, self.Wg, self.cw[i]), np.interp(X, self.Wg, self.ew[i])

    def act_ret(self, a, X, g, d):
        i = a - self.p.retire
        c = np.zeros_like(X); e = np.zeros_like(X)
        if len(self.gs) == 1:
            for dd in (0, 1):
                m = d == dd
                if m.any():
                    c[m] = np.interp(X[m], self.Wg, self.cs[0][dd, i])
                    e[m] = np.interp(X[m], self.Wg, self.es[0][dd, i])
            return c, e
        j = np.clip(np.searchsorted(self.gs, g) - 1, 0, len(self.gs) - 2)
        t = np.clip((g - self.gs[j]) / (self.gs[j + 1] - self.gs[j]), 0, 1)
        for jj in range(len(self.gs) - 1):
            for dd in (0, 1):
                m = (j == jj) & (d == dd)
                if not m.any():
                    continue
                c_lo = np.interp(X[m], self.Wg, self.cs[jj][dd, i]); c_hi = np.interp(X[m], self.Wg, self.cs[jj + 1][dd, i])
                e_lo = np.interp(X[m], self.Wg, self.es[jj][dd, i]); e_hi = np.interp(X[m], self.Wg, self.es[jj + 1][dd, i])
                c[m] = (1 - t[m]) * c_lo + t[m] * c_hi
                e[m] = (1 - t[m]) * e_lo + t[m] * e_hi
        return c, e


def simulate_ltc(p, pol, n=20000, seed=1):
    """pol: LTCPolicy or RuleOfThumb. Returns include disability years and years in which care costs could not be paid"""
    rng = np.random.default_rng(seed)
    W = np.full(n, p.w0); alive = np.ones(n, bool); d = np.zeros(n, int)
    g = np.zeros(n); alpha = np.zeros(n); st = {}; a65 = np.zeros(n, bool)
    welfare = np.zeros(n); bq = np.zeros(n); exhausted = np.zeros(n, bool)
    dis_years = np.zeros(n); short_years = np.zeros(n); ever = np.zeros(n, bool)
    gap_total = np.zeros(n); gap_years = np.zeros(n)
    C = np.full((p.end - p.start, n), np.nan)
    is_dp = hasattr(pol, "act_ret")
    for a in range(p.start, p.end):
        Re, Rb = draw_returns(p, n, rng)
        u_death = rng.random(n); z = rng.standard_normal(n); u_dis = rng.random(n)
        if a == p.retire:
            a65 = alive.copy()      # 2026-11-27: alpha and g are returned only for those alive at 65
        if is_dp and a == p.retire and pol.load is not None:
            alpha = np.interp(W, pol.Wg, pol.alpha); g = alpha * W / pol.F; W = (1 - alpha) * W
        gi = g if a >= p.retire else 0.0
        m = med_mean(p, a) * (np.exp(p.med_sigma * z - p.med_sigma ** 2 / 2) if p.med_sigma > 0 else 1.0)
        care = p.ltc_cost * d
        raw = W + income(p, a) + gi - m - care
        X = np.maximum(raw, 0.0)
        gap_i = np.where(alive, np.maximum(p.cmin - raw, 0.0), 0.0)
        gap_total += gap_i; gap_years += (gap_i > 0)
        if is_dp:
            c, e = pol.act_work(a, X) if a < p.retire else pol.act_ret(a, X, g, d)
        else:
            c, e = pol.act(a, W, st)
        c = np.where(alive, np.minimum(np.maximum(c, p.cmin), np.maximum(X, p.cmin)), np.nan)
        S = np.maximum(X - np.nan_to_num(c), 0)
        Wn = S * (e * Re + (1 - e) * Rb)
        i = a - p.start; C[i] = c
        enj = enjoyment(p, a) * np.where(d == 1, p.ltc_qol, 1.0)
        welfare += np.where(alive, p.beta ** i * enj * util(p, np.nan_to_num(c, nan=1.0)), 0)
        if a >= p.retire:
            exhausted |= alive & (W < 0.05)
            dis_years += alive & (d == 1)
            short_years += alive & (d == 1) & (raw < p.cmin)
        s0 = surv(p, a); s_i = np.where(d == 1, s0 ** p.ltc_mort, s0)
        dies = alive & ((u_death > s_i) | (a == p.end - 1))
        bq[dies] = Wn[dies]
        alive = alive & ~dies
        newd = alive & (d == 0) & (u_dis < ltc_h(p, a))
        d = np.where(newd, 1, d); ever |= newd
        W = np.where(alive, Wn, 0.0)
    return dict(C=C, welfare=welfare, bq=bq, exhausted=exhausted, alpha=alpha[a65], g=g[a65], alive65=a65,
                dis_years=dis_years, short_years=short_years, ever=ever, gap=gap_total, gap_years=gap_years)
