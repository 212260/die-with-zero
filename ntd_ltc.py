"""Python reference for the dashboard's long-term-care (LTC) scenario (for education and research only; not investment advice).
Independent implementation (exact expectations with np.interp on every return draw, nothing shared with engine.js except the model's spec):
  state = (wealth, care in {0,1}); care is absorbing; healthy and surviving -> care with prob p(a)=min(h0*exp(k*(a-65)),0.95);
  care: yearly cost L (real, paid like a medical shock from cash on hand), survival = surv**mort; h0 solved by bisection so that the
  lifetime probability of ever needing care among people alive at max(start,65) equals `target`.
Writes dashboard/golden_ltc.js (LTC off/on pairs for 4 cases, nS=600 with moment matching, two solve seeds) for dashboard/test.html. Takes a few minutes.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dataclasses import replace
from multiprocessing import Pool
import die_with_zero_model as dz
from die_with_zero_model import Params, DPPolicy, simulate, income, after_tax, enjoyment, util, surv, med_mean, med_nodes, draw_returns
import ntd_golden as ng

def onset_hazard(p, target, k=0.08):
    ages = list(range(p.start, p.end)); i0 = max(65 - p.start, 0)
    s = [surv(p, a) if a < p.end - 1 else 0.0 for a in ages]
    def ever(h0):
        h, e = 1.0, 0.0
        for i in range(i0, len(ages)):
            pr = min(h0 * np.exp(k * (ages[i] - 65)), 0.95)
            e += h * s[i] * pr; h *= s[i] * (1 - pr)
        return e
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ever(mid) < target else (lo, mid)
    h0 = (lo + hi) / 2
    return np.array([0.0 if i < i0 else min(h0 * np.exp(k * (ages[i] - 65)), 0.95) for i in range(len(ages))]), ever(h0)

def solve_ltc(p, L, mort, onset):
    rng = np.random.default_rng(p.solve_seed)
    Re, Rb = draw_returns(p, p.nS, rng)
    if p.moment_match: Re, Rb = Re * (1 + p.mu_e) / Re.mean(), Rb * (1 + p.mu_b) / Rb.mean()
    Wg = p.wmax * np.linspace(0, 1, p.nW) ** 2.5; fr = np.linspace(0, 1, p.nC) ** p.c_pow; ages = np.arange(p.start, p.end)
    Bg = p.b * np.log1p(Wg); V = [Bg.copy(), Bg.copy()]
    mult, wts = med_nodes(p)
    cp = np.zeros((2, len(ages), p.nW)); ep = np.zeros((2, len(ages), p.nW))
    for ia in range(len(ages) - 1, -1, -1):
        a = ages[ia]; s0 = surv(p, a); s1 = s0 ** mort; pon = onset[ia]
        avail = np.maximum(Wg - p.cmin, 0.0); c = p.cmin + fr[None, :] * avail[:, None]; S = np.maximum(Wg[:, None] - c, 0.0)
        flow = enjoyment(p, a) * util(p, c)
        Vc = []
        for st in (0, 1):
            best = np.full(c.shape, -np.inf); beste = np.zeros(c.shape)
            for e in p.e_grid:
                R = after_tax(p, e * Re + (1 - e) * Rb); Wn = np.minimum(S[:, :, None] * R[None, None, :], p.wmax)
                f0 = np.interp(Wn.ravel(), Wg, V[0]).reshape(Wn.shape).mean(-1); f1 = np.interp(Wn.ravel(), Wg, V[1]).reshape(Wn.shape).mean(-1)
                Bn = np.interp(Wn.ravel(), Wg, Bg).reshape(Wn.shape).mean(-1)
                F = f1 if st else (1 - pon) * f0 + pon * f1; sv = s1 if st else s0
                q = flow + p.beta * (sv * F + (1 - sv) * Bn)
                upd = q > best; best = np.where(upd, q, best); beste = np.where(upd, e, beste)
            k = best.argmax(1); idx = np.arange(p.nW)
            cp[st, ia] = c[idx, k]; ep[st, ia] = beste[idx, k]; Vc.append(best[idx, k])
        m = med_mean(p, a) * mult; Vn = []
        for st in (0, 1):
            Xn = np.maximum(Wg[:, None] + income(p, a) - m[None, :] - (L if st else 0.0), 0.0)
            Vn.append((wts[None, :] * np.interp(Xn.ravel(), Wg, Vc[st]).reshape(Xn.shape)).sum(1))
        if p.house_h > 0 and a == p.house_age: Vn = [np.interp(Wg + p.house_h, Wg, v) for v in Vn]
        V = Vn
    return Wg, cp, ep

def simulate_ltc(p, L, mort, onset, Wg, cp, ep, n, seed):
    rng = np.random.default_rng(seed); T = p.end - p.start
    W = np.full(n, p.w0); alive = np.ones(n, bool); care = np.zeros(n, bool); ever = np.zeros(n, bool)
    Wm = np.full((T, n), np.nan); Tot = np.full((T, n), np.nan); Cm = np.zeros((T, n)); ltc_cost = np.zeros(n); bq = np.zeros(n); exh = np.zeros(n, bool)
    for i in range(T):
        a = p.start + i
        Re, Rb = draw_returns(p, n, rng); z = rng.standard_normal(n); ud = rng.random(n); uo = rng.random(n)
        if p.house_h > 0 and a == p.house_age: W = np.where(alive, W + p.house_h, W)
        m = med_mean(p, a) * np.exp(p.med_sigma * z - p.med_sigma ** 2 / 2)
        cost = np.where(care, L, 0.0)
        X = np.maximum(W + income(p, a) - m - cost, 0.0)
        cc = np.where(care, np.interp(X, Wg, cp[1, i]), np.interp(X, Wg, cp[0, i])); e = np.where(care, np.interp(X, Wg, ep[1, i]), np.interp(X, Wg, ep[0, i]))
        cc = np.minimum(np.maximum(cc, p.cmin), np.maximum(X, p.cmin))
        Wn = np.maximum(X - cc, 0.0) * after_tax(p, e * Re + (1 - e) * Rb)
        Wm[i] = np.where(alive, W, np.nan); Tot[i] = np.where(alive, cc + m, np.nan); ltc_cost += np.where(alive, cost, 0.0)
        if a >= p.retire: exh |= alive & (W < 0.05)
        sv = np.where(care, surv(p, a) ** mort, surv(p, a))
        dies = alive & ((ud > sv) | (a == p.end - 1))
        bq = np.where(dies, Wn, bq); alive_next = alive & ~dies
        newly = alive_next & ~care & (uo < onset[i]); ever |= newly; care = care | newly
        W = np.where(alive_next, Wn, 0.0); alive = alive_next
    i65 = max(65 - p.start, 0); al = ~np.isnan(Wm[i65])
    return dict(retW=float(np.nanmedian(Wm[p.retire - p.start])), c65=float(np.nanmedian(Tot[max(65 - p.start, 0)])), bq=float(np.median(bq)), exh=float(exh.mean()),
                ever=float(ever[al].mean()), costMean=float(ltc_cost.mean()), W={a: float(np.nanmedian(Wm[a - p.start])) for a in (65, 75, 85)})

CASES = [("基準＋長照 12.2 萬", dict(), 122000), ("基準＋長照 25.2 萬", dict(), 252000), ("死時剩零 b=0＋長照 12.2 萬", dict(b=0.0), 122000), ("最低所得 20%＋長照 12.2 萬", "q1", 122000)]

def job(x):
    ci, seed = x
    name, over, cost = CASES[ci]
    if over == "q1": over = dict(incomeWork=ng.q1, incomeRet=round(ng.q1 * ng.D["ret_income"] / ng.INC_MEAN), w0=round(0.3 * ng.q1))
    p, U = ng.build(over); p = replace(p, solve_seed=seed, moment_match=True)
    out = {}
    pol = DPPolicy(p, "x"); r = simulate(p, pol, n=4000, seed=7)
    from ntd_common import total_cons
    T = total_cons(p, r); i65 = max(65 - p.start, 0)
    out["off"] = dict(retW=float(np.nanmedian(r["W"][p.retire - p.start])), c65=float(np.nanmedian(T[i65])), bq=float(np.median(r["bq"])), exh=float(r["exhausted"].mean()))
    onset, ever = onset_hazard(p, 0.1647)
    Wg, cp, ep = solve_ltc(p, cost / U, 2.0, onset)
    out["on"] = simulate_ltc(p, cost / U, 2.0, onset, Wg, cp, ep, 4000, 7); out["on"]["target"] = ever
    return ci, seed, U, out

if __name__ == "__main__":
    grid = [(c, s) for c in range(len(CASES)) for s in (0, 1)]
    with Pool(min(8, os.cpu_count() or 4)) as pool:
        res = pool.map(job, grid)
    cases = []
    for ci, (name, over, cost) in enumerate(CASES):
        rs = [(s, o) for c, s, U, o in res if c == ci]
        cases.append(dict(name=name, over=over if isinstance(over, dict) else "q1", cost=cost, py=[o for _, o in rs]))
        for s, o in rs:
            print(f"{name} seed{s}: off retW={o['off']['retW']:.3f} c65={o['off']['c65']:.4f} bq={o['off']['bq']:.3f} | on retW={o['on']['retW']:.3f} c65={o['on']['c65']:.4f} bq={o['on']['bq']:.3f} ever={o['on']['ever']:.3f} costMean={o['on']['costMean']:.3f}")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard", "golden_ltc.js"), "w", encoding="utf-8") as f:
        f.write("// generated by ntd_ltc.py (Python reference, nS=600 + moment matching, solve seeds 0 and 1). Amounts in units of U (NT$/yr of working-period income).\nconst DWZ_GOLDEN_LTC = " + json.dumps(dict(cases=cases)) + ";\n")
