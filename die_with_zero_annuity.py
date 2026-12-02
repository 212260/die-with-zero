"""
Die with Zero model: adds an annuitization option (for education and research only; not investment advice)

At age 65, a share alpha of wealth can be converted at once into a lifetime real annuity:
  annual annuity payment g = alpha * W65 / (F * (1 + load))
  F    = annuity present-value factor from the model's mortality and bond return (fair price)
  load = insurer's loading (0 = actuarially fair; 0.15 = 15% more expensive)
Money spent on the annuity leaves no bequest, but pays for as long as one lives, hedging longevity risk.

Method: solve the retirement-period (ages 65-99) dynamic program separately for a grid of annuity income levels g,
      choose the best alpha at 65, then use that as the terminal value at 64 to solve the working period backward.
Prerequisite: die_with_zero_model.py must be in the same folder as this file.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from die_with_zero_model import (Params, income, enjoyment, surv, util, bequest,
                                 draw_returns, DPPolicy, simulate, med_mean, med_nodes)

G_GRID = np.array([0.0, 0.05, 0.1, 0.2, 0.35, 0.55, 0.8, 1.2, 2.0])
ALPHAS = np.linspace(0, 1, 11)


def backstep(p, a, V, Wg, Re, Rb, extra=0.0, s=None, enj=1.0, care=0.0, bonus=0.0):
    """s: override survival probability (lower for disabled); enj: enjoyment multiplier; care: this year's LTC care cost (deducted from cash on hand)"""
    fr = np.linspace(0, 1, p.nC)
    use_med = p.med_scale > 0
    X = Wg.copy() if use_med else Wg + income(p, a) + extra      # medical mode: the state is cash on hand after paying medical costs
    avail = np.maximum(X - p.cmin, 0.0)
    c = p.cmin + fr[None, :] * avail[:, None]
    S = np.maximum(X[:, None] - c, 0.0)
    flow = enj * enjoyment(p, a) * util(p, c) + bonus
    s = surv(p, a) if s is None else s
    Bg = bequest(p, Wg)
    best = np.full(c.shape, -np.inf); beste = np.zeros(c.shape)
    for e in p.e_grid:
        R = e * Re + (1 - e) * Rb
        Wn = np.minimum(S[:, :, None] * R[None, None, :], p.wmax)
        Vn = np.interp(Wn.ravel(), Wg, V).reshape(Wn.shape).mean(-1)
        Bn = np.interp(Wn.ravel(), Wg, Bg).reshape(Wn.shape).mean(-1)
        q = flow + p.beta * (s * Vn + (1 - s) * Bn)
        upd = q > best
        best = np.where(upd, q, best); beste = np.where(upd, e, beste)
    k = best.argmax(1); idx = np.arange(len(Wg))
    Vst = best[idx, k]
    if use_med:
        mult, wts = med_nodes(p)
        m = med_mean(p, a) * mult
        Xn = np.maximum(Wg[:, None] + income(p, a) + extra - care - m[None, :], 0.0)
        Vst = (wts[None, :] * np.interp(Xn.ravel(), Wg, Vst).reshape(Xn.shape)).sum(1)
    return Vst, c[idx, k], beste[idx, k]


def annuity_factor(p, load):
    # discount rate: with historical returns use the sample bond mean (gross return - 1), otherwise Params.mu_b (fixed 2026-11-26: previously always used the default mu_b=1%)
    mb = float(p.hist[:, 1].mean() - 1) if getattr(p, "hist", None) is not None else p.mu_b
    F, surv_cum = 0.0, 1.0
    for k, a in enumerate(range(p.retire, p.end)):
        F += surv_cum / (1 + mb) ** k
        surv_cum *= surv(p, a)
    return F * (1 + load)


class AnnuityPolicy:
    def __init__(self, p, load, name):
        self.p, self.load, self.name = p, load, name
        rng = np.random.default_rng(p.solve_seed)
        if p.hist is not None and p.exact_hist:
            Re, Rb = p.hist[:, 0].copy(), p.hist[:, 1].copy()
        else:
            Re, Rb = draw_returns(p, p.nS, rng)
        Wg = p.wmax * np.linspace(0, 1, p.nW) ** 2.5
        self.Wg = Wg
        nR = p.end - p.retire
        # retirement period: solve once for each g
        self.Vr, self.cr, self.er = [], [], []
        for g in G_GRID:
            V = bequest(p, Wg)
            cp = np.zeros((nR, p.nW)); ep = np.zeros((nR, p.nW))
            for a in range(p.end - 1, p.retire - 1, -1):
                V, cp[a - p.retire], ep[a - p.retire] = backstep(p, a, V, Wg, Re, Rb, extra=g)
            self.Vr.append(V); self.cr.append(cp); self.er.append(ep)
        self.Vr = np.array(self.Vr)
        # choose alpha at 65
        self.F = annuity_factor(p, load)
        best = np.full(p.nW, -np.inf); self.alpha = np.zeros(p.nW)
        for al in ALPHAS:
            g = al * Wg / self.F
            Wr = (1 - al) * Wg
            Vg = np.array([np.interp(Wr, Wg, self.Vr[i]) for i in range(len(G_GRID))])
            j = np.clip(np.searchsorted(G_GRID, g) - 1, 0, len(G_GRID) - 2)
            t = np.clip((g - G_GRID[j]) / (G_GRID[j + 1] - G_GRID[j]), 0, 1)
            n = np.arange(p.nW)
            v = (1 - t) * Vg[j, n] + t * Vg[j + 1, n]
            upd = v > best + 1e-12
            best = np.where(upd, v, best); self.alpha = np.where(upd, al, self.alpha)
        self.Vann = best
        # working period
        nA = p.retire - p.start
        self.cw = np.zeros((nA, p.nW)); self.ew = np.zeros((nA, p.nW))
        V = self.Vann
        for a in range(p.retire - 1, p.start - 1, -1):
            V, self.cw[a - p.start], self.ew[a - p.start] = backstep(p, a, V, Wg, Re, Rb)

    def act_work(self, a, W):
        i = a - self.p.start
        return np.interp(W, self.Wg, self.cw[i]), np.interp(W, self.Wg, self.ew[i])

    def act_retired(self, a, W, g):
        i = a - self.p.retire
        j = np.clip(np.searchsorted(G_GRID, g) - 1, 0, len(G_GRID) - 2)
        t = np.clip((g - G_GRID[j]) / (G_GRID[j + 1] - G_GRID[j]), 0, 1)
        c = np.zeros_like(W); e = np.zeros_like(W)
        for jj in range(len(G_GRID) - 1):
            m = j == jj
            if not m.any():
                continue
            c_lo = np.interp(W[m], self.Wg, self.cr[jj][i]); c_hi = np.interp(W[m], self.Wg, self.cr[jj + 1][i])
            e_lo = np.interp(W[m], self.Wg, self.er[jj][i]); e_hi = np.interp(W[m], self.Wg, self.er[jj + 1][i])
            c[m] = (1 - t[m]) * c_lo + t[m] * c_hi
            e[m] = (1 - t[m]) * e_lo + t[m] * e_hi
        return c, e


def simulate_ann(p, pol, n=20000, seed=1, shift=0.0):
    """Same random numbers as simulate; buys the annuity at 65 according to pol"""
    rng = np.random.default_rng(seed)
    W = np.full(n, p.w0); alive = np.ones(n, bool)
    g = np.zeros(n); alpha = np.zeros(n); a65 = np.zeros(n, bool)
    welfare = np.zeros(n); bq = np.zeros(n); exhausted = np.zeros(n, bool)
    C = np.full((p.end - p.start, n), np.nan)
    for a in range(p.start, p.end):
        Re, Rb = draw_returns(p, n, rng)
        u_death = rng.random(n)
        if a == p.retire:
            a65 = alive.copy()      # 2026-11-27: alpha and g are returned only for those alive at 65 (previously averaged together with the 0s of those who did not reach 65, understating the annuitization share by about 12%)
            alpha = np.interp(W, pol.Wg, pol.alpha)
            g = alpha * W / pol.F
            W = (1 - alpha) * W
        gi = g if a >= p.retire else 0
        if p.med_scale > 0:
            z = rng.standard_normal(n)
            m = med_mean(p, a) * (np.exp(p.med_sigma * z - p.med_sigma ** 2 / 2) if p.med_sigma > 0 else 1.0)
            X = np.maximum(W + income(p, a) + gi - m, 0.0)
            inp = X
        else:
            X = W + income(p, a) + gi
            inp = W
        if a < p.retire:
            c, e = pol.act_work(a, inp)
        else:
            c, e = pol.act_retired(a, inp, g)
        c = np.where(alive, np.minimum(np.maximum(c, p.cmin), np.maximum(X, p.cmin)), np.nan)
        S = np.maximum(X - np.nan_to_num(c), 0)
        Wn = S * (e * Re + (1 - e) * Rb)
        i = a - p.start
        C[i] = c
        welfare += np.where(alive, p.beta ** i * enjoyment(p, a) * util(p, np.nan_to_num(c, nan=1.0)), 0)
        if a >= p.retire:
            exhausted |= alive & (W < 0.05)
        dies = alive & ((u_death > surv(p, a, shift)) | (a == p.end - 1))
        bq[dies] = Wn[dies]
        alive = alive & ~dies
        W = np.where(alive, Wn, 0.0)
    return dict(C=C, welfare=welfare, bq=bq, exhausted=exhausted, alpha=alpha[a65], g=g[a65], alive65=a65)


def stats(name, r, p):
    Cl = r["C"][p.retire - p.start:]
    ok = ~np.isnan(Cl)
    low = (Cl[ok] < 0.5).mean()
    print(f"{name:<22} 福利={r['welfare'].mean():7.2f}  遺產中位數={np.median(r['bq']):5.2f}  "
          f"財富耗盡率={r['exhausted'].mean():5.1%}  退休後「低消費(<0.5)」占存活年數={low:5.1%}  "
          f"晚年(85歲)消費P10={np.nanpercentile(r['C'][85 - p.start], 10):4.2f}")


def main():
    base = Params()
    sims, pols = {}, {}
    pols["無年金"] = DPPolicy(base, "no-ann")
    r0 = simulate(base, pols["無年金"])
    r0s = simulate(base, pols["無年金"], shift=5.0)
    print("== 基準（壽命依模型）==")
    stats("無年金", r0, base)
    stress = {"無年金": r0s}
    sims["無年金"] = r0
    for load in (0.0, 0.15, 0.30):
        nm = f"可買年金 load={load:.0%}"
        pol = AnnuityPolicy(base, load, nm)
        pols[nm] = pol
        sims[nm] = simulate_ann(base, pol)
        stress[nm] = simulate_ann(base, pol, shift=5.0)
        stats(nm, sims[nm], base)
        al = sims[nm]["alpha"]
        print(f"    -> 65 歲平均年金化比例={al.mean():.0%}（中位數 {np.median(al):.0%}），"
              f"年金年領額中位數={np.median(sims[nm]['g']):.2f}，年金價格因子 F={pol.F:.1f}")
    print("\n== 壓力：實際多活 5 年（定價仍用原死亡率）==")
    for k, r in stress.items():
        stats(k, r, base)
    # median consumption by age
    print("\n== 分年齡中位數消費 ==")
    ages = [45, 55, 65, 75, 85, 95]
    print("年齡                " + "  ".join(f"{a:>5}" for a in ages))
    for k, r in sims.items():
        print(f"{k:<20}" + "  ".join(f"{np.nanmedian(r['C'][a - base.start]):5.2f}" for a in ages))
    # figures
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.8))
    x = np.arange(base.start, base.end)
    cols = ("tab:red", "tab:blue", "tab:green", "tab:purple")
    for (k, r), col in zip(sims.items(), cols):
        ax[0].plot(x, np.nanmedian(r["C"], axis=1), label=k, color=col)
        ax[1].plot(x, np.nanpercentile(r["C"], 10, axis=1), label=k, color=col)
    ax[0].set_title("中位數消費"); ax[1].set_title("較差情境(P10)的消費"); ax[0].legend(fontsize=8)
    for a_ in ax[:2]:
        a_.set_xlabel("年齡")
    al = sims["可買年金 load=15%"]["alpha"]
    ax[2].hist(al, bins=np.linspace(-0.05, 1.05, 12), color="tab:blue")
    ax[2].set_title("65 歲年金化比例分布（load=15%）"); ax[2].set_xlabel("財富中買年金的比例")
    plt.tight_layout(); plt.savefig("die_with_zero_annuity_results.png", dpi=130)
    print("\n圖已存：die_with_zero_annuity_results.png")


if __name__ == "__main__":
    main()
