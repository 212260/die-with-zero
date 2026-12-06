"""
Die with Zero life-cycle model (for education and research only; not investment advice)

Turns the ideas of 'Die with Zero' into a computable model:
  1. The goal is to maximize lifetime 'experience utility', not to leave the most wealth
  2. The value of experiences changes with age (health / stamina decline)   -> enjoyment(age)
  3. Memory dividend: the earlier the spending on experiences, the longer it pays off   -> memory dividend
  4. The value of bequests / early gifts is adjustable (b=0 means 'die with zero')   -> bequest weight b
  5. Longevity risk and market risk must be handled (otherwise spending down to zero is infeasible)   -> Gompertz mortality + random returns
Units: all amounts are in multiples of annual working-life income (= 1). Returns are real.

Method: backward induction (dynamic programming); state = (age, wealth),
      decision = (this year's consumption, equity share); returns use fixed random scenarios (common random numbers).
"""
import numpy as np
from dataclasses import dataclass

@dataclass
class Params:
    start: int = 30
    retire: int = 65
    end: int = 100               # death is certain at age `end`
    w0: float = 0.5              # initial wealth (multiple of annual income)
    income: float = 1.0          # working-life income
    pension: float = 0.4         # post-retirement pension / social insurance (real, lifelong)
    pension_infl: float = 0.0    # annual inflation eroding the pension's real value after retirement (0 = fully indexed; >0 = nominal, fixed-amount annuity)
    tax_work: float = 0.0        # effective tax rate on working-life income (income tax / social-insurance burden; assumption, 0 = pre-tax)
    tax_pension: float = 0.0     # effective tax rate on post-retirement pension income (assumption)
    tax_gain: float = 0.0        # tax rate on positive portfolio gains each year, losses not offset (assumption; 0 = no tax on investment gains)
    cmin: float = 0.25           # minimum guaranteed living consumption
    beta: float = 0.98           # time preference (discount factor)
    A: float = 2.0               # utility shift (makes the utility of being alive positive)
    gamma: float = 1.0           # relative risk aversion (1 = log; larger = more averse to consumption volatility, more smoothing)
    b: float = 0.0               # bequest utility weight (0 = die with zero)
    memory: float = 0.30         # memory dividend: experience weight is 30% higher when young, declining linearly to 0
    health_mid: float = 72.0     # midpoint age of the decline in enjoyment capacity
    health_scale: float = 8.0
    health_floor: float = 0.30   # floor of enjoyment capacity in old age
    mort_mode: float = 86.0      # Gompertz mode (roughly near Taiwan's life expectancy)
    mort_disp: float = 9.5
    mu_e: float = 0.05           # real equity return (annual)
    sd_e: float = 0.17
    mu_b: float = 0.010          # real bond return
    sd_b: float = 0.05
    corr: float = 0.0
    nW: int = 160
    wmax: float = 80.0
    nC: int = 60
    nS: int = 120                # number of return scenarios
    e_grid: tuple = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
    exact_hist: bool = False     # True: solve using all historical returns with equal weights (no sampling), removing solver noise
    solve_seed: int = 0          # random seed for drawing return scenarios when solving (change it to check whether results are just noise)
    c_pow: float = 1.0           # consumption options are cmin + (j/(nC-1))**c_pow * available cash; c_pow>1 packs more options at low fractions (the dashboard uses nC=80, c_pow=3)
    moment_match: bool = False   # rescale the drawn solve-time return sample so its mean equals 1+mu exactly (removes the seed noise of the sample mean; the dashboard engine always does this)
    surv_table: object = None   # official life table: dict {age: death probability qx}; None = use the Gompertz assumption
    med_scale: float = 0.0       # out-of-pocket medical cost: annual spending at 65 (multiple of income); 0 = no medical spending
    med_k: float = 0.03          # annual growth rate of out-of-pocket medical cost after 65 (assumption)
    med_work: float = 0.0        # out-of-pocket medical cost during working life (multiple of income)
    med_sigma: float = 0.0       # lognormal dispersion of out-of-pocket medical cost (mean unchanged); 0 = no random shocks
    med_n: int = 5               # number of Gauss-Hermite nodes for medical shocks (used in solving)
    med_discrete_sim: bool = False  # True: also draw shocks from the discrete nodes in simulation (checks solve/simulate consistency)
    ltc_cost: float = 0.0        # annual care cost when disabled (multiple of income); 0 = no LTC disability
    ltc_mort: float = 2.0        # hazard-rate multiplier for disabled people (assumption)
    ltc_qol: float = 1.0         # enjoyment-capacity multiplier for disabled people (1 = financial effect only; assumption)
    ltc_h0: float = 0.0          # annual disability onset probability at 65 (calibrated by calibrate_ltc)
    ltc_k: float = 0.08          # exponential growth of onset probability with age (assumption)
    house_h: float = 0.0         # net housing equity (multiple of income), converted to cash all at once at the start of age house_age (downsizing / reverse mortgage); 0 = none
    house_age: int = 75
    gift_on: bool = False        # True: within the gift window, a share s of wealth can be given to children each year (rule 5)
    birth_age: float = 32.0      # parent's age at the child's birth (assumption)
    gift_c_lo: float = 26.0      # gift window: lower bound of child's age (book summary: 26-35)
    gift_c_hi: float = 35.0      # gift window: upper bound of child's age
    gift_b: float = 0.3          # altruism weight b_g for gifts / bequests (same scale as b)
    gift_boost: float = 0.5      # money received when the child is young is worth `boost` times more (largest before the child is 26, 0 after 45); assumption
    gift_grid: tuple = (0.0, 0.05, 0.1, 0.2, 0.3, 0.5)
    inc_path: object = None      # optional age-specific income path (multiples of the unit), index = age - start; None = flat `income` before retirement and `pension` after
    hist: object = None          # historical real returns, ndarray [n,2] = (gross equity return, gross bond return); None = use the lognormal assumption

def income(p, a):
    if p.inc_path is not None:
        v = float(p.inc_path[a - p.start])
        return v * (1.0 - p.tax_work) if a < p.retire else v * (1.0 - p.tax_pension) / (1.0 + p.pension_infl) ** (a - p.retire)
    if a < p.retire:
        return p.income * (1.0 - p.tax_work)
    return p.pension * (1.0 - p.tax_pension) / (1.0 + p.pension_infl) ** (a - p.retire)

def after_tax(p, R):
    """Gross portfolio return factor -> after-tax factor: tax_gain is levied on positive gains only (no loss offset)"""
    return R if p.tax_gain <= 0 else np.where(R > 1.0, 1.0 + (R - 1.0) * (1.0 - p.tax_gain), R)

def med_mean(p, a):
    """Average out-of-pocket medical cost at age a (multiple of income)"""
    if p.med_scale <= 0:
        return 0.0
    return p.med_work if a < p.retire else p.med_scale * float(np.exp(p.med_k * (a - p.retire)))

def med_nodes(p):
    """Discretization of medical shocks: multipliers (mean 1) and probabilities"""
    if p.med_sigma <= 0:
        return np.array([1.0]), np.array([1.0])
    z, w = np.polynomial.hermite_e.hermegauss(p.med_n)
    w = w / w.sum()
    mult = np.exp(p.med_sigma * z - p.med_sigma ** 2 / 2)
    mult = mult / float((w * mult).sum())
    return mult, w

def enjoyment(p, a):
    """Enjoyment capacity x memory-dividend weight"""
    health = p.health_floor + (1 - p.health_floor) / (1 + np.exp((a - p.health_mid) / p.health_scale))
    mem = 1.0 + p.memory * (1 - (a - p.start) / (p.end - p.start))
    return health * mem

def surv(p, a, shift=0.0):
    """Probability of surviving from age a to a+1 (Gompertz)"""
    if p.surv_table is not None:
        q = min(max(p.surv_table[a], 0.0), 1.0)
        return float((1.0 - q) ** np.exp(-shift / p.mort_disp))   # shift years ~ hazard rate scaled down proportionally
    m = p.mort_mode + shift
    H = lambda x: np.exp((x - m) / p.mort_disp)
    return float(np.exp(-(H(a + 1) - H(a))))

def util(p, c):
    if abs(p.gamma - 1.0) < 1e-9:
        return np.log(c) + p.A
    return (c ** (1.0 - p.gamma) - 1.0) / (1.0 - p.gamma) + p.A

def bequest(p, W):
    return p.b * np.log1p(W)

def gift_phi(p, child_age):
    """Value multiplier of money received by a child at age child_age: 1+boost before 26, 1 after 45 (linear decline)"""
    return 1.0 + p.gift_boost * float(np.clip((45.0 - child_age) / (45.0 - 26.0), 0.0, 1.0))

def gift_window(p, a):
    c = a - p.birth_age
    return p.gift_on and (p.gift_c_lo <= c <= p.gift_c_hi) and a < p.end

def gift_util(p, a, G):
    return p.gift_b * gift_phi(p, a - p.birth_age) * np.log1p(G)

def draw_returns(p, n, rng):
    if p.hist is not None:
        idx = rng.integers(0, len(p.hist), n)
        return p.hist[idx, 0], p.hist[idx, 1]
    z1 = rng.standard_normal(n)
    z2 = p.corr * z1 + np.sqrt(1 - p.corr ** 2) * rng.standard_normal(n)
    def lognorm(mu, sd, z):
        s2 = np.log(1 + (sd / (1 + mu)) ** 2)
        return np.exp(np.log(1 + mu) - s2 / 2 + np.sqrt(s2) * z)
    return lognorm(p.mu_e, p.sd_e, z1), lognorm(p.mu_b, p.sd_b, z2)

def solve(p):
    rng = np.random.default_rng(p.solve_seed)
    if p.hist is not None and p.exact_hist:
        Re, Rb = p.hist[:, 0].copy(), p.hist[:, 1].copy()
    else:
        Re, Rb = draw_returns(p, p.nS, rng)
        if p.moment_match: Re, Rb = Re * (1 + p.mu_e) / Re.mean(), Rb * (1 + p.mu_b) / Rb.mean()
    Wg = p.wmax * np.linspace(0, 1, p.nW) ** 2.5
    ages = np.arange(p.start, p.end)
    fr = np.linspace(0, 1, p.nC) ** p.c_pow
    V = bequest(p, Wg)                      # value at age end
    cpol = np.zeros((len(ages), p.nW))
    epol = np.zeros((len(ages), p.nW))
    gpol = np.zeros((len(ages), p.nW))
    use_med = p.med_scale > 0
    mult, wts = med_nodes(p)
    for ia in range(len(ages) - 1, -1, -1):
        a = ages[ia]
        X = Wg.copy() if use_med else Wg + income(p, a)    # medical mode: the state is cash on hand after paying medical costs
        avail = np.maximum(X - p.cmin, 0.0)
        c = p.cmin + fr[None, :] * avail[:, None]          # [W, C]
        S = np.maximum(X[:, None] - c, 0.0)
        flow = enjoyment(p, a) * util(p, c)
        s = surv(p, a)
        Bg = bequest(p, Wg)
        best = np.full(c.shape, -np.inf); beste = np.zeros(c.shape)
        for e in p.e_grid:
            R = after_tax(p, e * Re + (1 - e) * Rb)
            Wn = np.minimum(S[:, :, None] * R[None, None, :], p.wmax)
            Vn = np.interp(Wn.ravel(), Wg, V).reshape(Wn.shape).mean(-1)
            Bn = np.interp(Wn.ravel(), Wg, Bg).reshape(Wn.shape).mean(-1)
            q = flow + p.beta * (s * Vn + (1 - s) * Bn)
            upd = q > best
            best = np.where(upd, q, best); beste = np.where(upd, e, beste)
        k = best.argmax(1)
        idx = np.arange(p.nW)
        V = best[idx, k]
        cpol[ia] = c[idx, k]; epol[ia] = beste[idx, k]
        if use_med:
            m = med_mean(p, a) * mult
            Xn = np.maximum(Wg[:, None] + income(p, a) - m[None, :], 0.0)
            V = (wts[None, :] * np.interp(Xn.ravel(), Wg, V).reshape(Xn.shape)).sum(1)
        if p.house_h > 0 and a == p.house_age:
            V = np.interp(Wg + p.house_h, Wg, V)
        if gift_window(p, a):
            bestg = np.full(p.nW, -np.inf); gs = np.zeros(p.nW)
            for sh in p.gift_grid:
                val = gift_util(p, a, sh * Wg) + np.interp((1 - sh) * Wg, Wg, V)
                upd = val > bestg + 1e-12
                bestg = np.where(upd, val, bestg); gs = np.where(upd, sh, gs)
            V = bestg; gpol[ia] = gs
    solve.last_gpol = gpol
    return Wg, ages, cpol, epol

# ---------- policies ----------
class DPPolicy:
    def __init__(self, p, name):
        self.p, self.name = p, name
        self.Wg, self.ages, self.cpol, self.epol = solve(p)
        self.gpol = solve.last_gpol
        self.cash_state = p.med_scale > 0     # True: act's input is cash on hand after paying medical costs
    def act(self, a, W, st):
        ia = a - self.p.start
        return np.interp(W, self.Wg, self.cpol[ia]), np.interp(W, self.Wg, self.epol[ia])

class RuleOfThumb:
    """Conventional approach: save 15% during working life, 60% equities; from 65 withdraw 4% of wealth at 65 each year (fixed in real terms)"""
    def __init__(self, p, name="傳統 4% 法則"):
        self.p, self.name = p, name
    def act(self, a, W, st):
        p = self.p
        if a < p.retire:
            c = np.full_like(W, 0.85 * p.income)
        else:
            if "w65" not in st:
                st["w65"] = W.copy()
            c = p.pension + 0.04 * st["w65"]
        X = W + income(p, a)
        c = np.maximum(np.minimum(c, X), p.cmin)
        return c, np.full_like(W, 0.6)

# ---------- simulation ----------
def simulate(p, pol, n=20000, seed=1, shift=0.0):
    rng = np.random.default_rng(seed)
    W = np.full(n, p.w0); alive = np.ones(n, bool); st = {}
    welfare = np.zeros(n); bq = np.zeros(n); death_age = np.full(n, p.end)
    exhausted = np.zeros(n, bool)
    gifts = np.zeros(n); gift_u = np.zeros(n); gift_age_sum = np.zeros(n)
    gap_total = np.zeros(n); gap_years = np.zeros(n)
    C = np.full((p.end - p.start, n), np.nan); WW = np.full_like(C, np.nan)
    for a in range(p.start, p.end):
        Re, Rb = draw_returns(p, n, rng)
        u_death = rng.random(n)
        if p.house_h > 0 and a == p.house_age:
            W = np.where(alive, W + p.house_h, W)
        if gift_window(p, a) and getattr(pol, "gpol", None) is not None:
            sh = np.interp(W, pol.Wg, pol.gpol[a - p.start])
            G = np.where(alive, sh * W, 0.0)
            W = W - G; gifts += G; gift_age_sum += G * a
            gift_u += np.where(alive, p.beta ** (a - p.start) * gift_util(p, a, G), 0.0)
        if p.med_scale > 0:
            mult, wts = med_nodes(p)
            z = rng.standard_normal(n)
            if p.med_sigma > 0 and p.med_discrete_sim:
                idx = rng.choice(len(mult), size=n, p=wts / wts.sum())
                m = med_mean(p, a) * mult[idx]
            else:
                m = med_mean(p, a) * (np.exp(p.med_sigma * z - p.med_sigma ** 2 / 2) if p.med_sigma > 0 else 1.0)
            raw_cash = W + income(p, a) - m
            gap_i = np.where(alive, np.maximum(p.cmin - raw_cash, 0.0), 0.0)
            gap_total += gap_i; gap_years += (gap_i > 0)
            X = np.maximum(raw_cash, 0.0)
            c, e = pol.act(a, X if getattr(pol, "cash_state", False) else W, st)
        else:
            c, e = pol.act(a, W, st)
            X = W + income(p, a)
        c = np.where(alive, np.minimum(np.maximum(c, p.cmin), np.maximum(X, p.cmin)), np.nan)
        S = np.maximum(X - np.nan_to_num(c), 0)
        Wn = S * after_tax(p, e * Re + (1 - e) * Rb)
        i = a - p.start
        C[i] = c; WW[i] = np.where(alive, W, np.nan)
        welfare += np.where(alive, p.beta ** i * enjoyment(p, a) * util(p, np.nan_to_num(c, nan=1.0)), 0)
        if a >= p.retire:
            exhausted |= alive & (W < 0.05)
        dies = alive & ((u_death > surv(p, a, shift)) | (a == p.end - 1))
        bq[dies] = Wn[dies]; death_age[dies] = a
        alive = alive & ~dies
        W = np.where(alive, Wn, 0.0)
    bq_u = p.beta ** (death_age - p.start + 1) * p.b * np.log1p(bq)
    return dict(C=C, W=WW, welfare=welfare, bq=bq, death_age=death_age, exhausted=exhausted,
                gap=gap_total, gap_years=gap_years, gifts=gifts, gift_u=gift_u, bq_u=bq_u, gift_age=np.where(gifts > 0, gift_age_sum / np.maximum(gifts, 1e-12), np.nan))

def summarize(name, r, p):
    print(f"{name:<26} 福利={r['welfare'].mean():7.2f}  "
          f"遺產中位數={np.median(r['bq']):6.2f}  遺產均值={r['bq'].mean():6.2f}  "
          f"遺產>10倍年收={np.mean(r['bq'] > 10):5.1%}  "
          f"退休後耗盡財富機率={r['exhausted'].mean():5.1%}")

def main():
    base = Params()
    pols = {
        "A 剩零 (b=0)": DPPolicy(base, "A"),
        "B 留些遺產 (b=0.3)": DPPolicy(Params(b=0.3), "B"),
        "C 傳統4%法則": RuleOfThumb(base),
    }
    print("== 基準情境（壽命依模型分布）==")
    res = {}
    for k, pol in pols.items():
        res[k] = simulate(base, pol)
        summarize(k, res[k], base)
    print("\n== 壓力測試：實際比預期多活 5 年 ==")
    for k, pol in pols.items():
        summarize(k, simulate(base, pol, shift=5.0), base)
    print("\n== 分年齡的中位數消費（單位：年收入）==")
    ages = [35, 45, 55, 65, 75, 85, 95]
    print("年齡      " + "  ".join(f"{a:>5}" for a in ages))
    for k in pols:
        row = [np.nanmedian(res[k]["C"][a - base.start]) for a in ages]
        print(f"{k:<16}" + "  ".join(f"{v:5.2f}" for v in row))
    print("\n== 敏感度：記憶紅利與時間偏好（b=0，只看 DP）==")
    for mem in (0.0, 0.3, 0.8):
        q = Params(memory=mem); r = simulate(q, DPPolicy(q, "x"))
        print(f"memory={mem:.1f}  45歲前平均消費={np.nanmean(r['C'][:15]):.2f}  "
              f"65歲後平均消費={np.nanmean(r['C'][35:]):.2f}  耗盡率={r['exhausted'].mean():.1%}")
    # figures
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(2, 2, figsize=(12, 8))
    x = np.arange(base.start, base.end)
    for k, col in zip(pols, ("tab:blue", "tab:green", "tab:red")):
        ax[0, 0].plot(x, np.nanmedian(res[k]["C"], axis=1), label=k, color=col)
    ax[0, 0].set_title("中位數消費（年收入=1）"); ax[0, 0].legend(); ax[0, 0].set_xlabel("年齡")
    W = res["A 剩零 (b=0)"]["W"]
    for q, al in ((10, .35), (25, .55), (50, 1.0)):
        ax[0, 1].plot(x, np.nanpercentile(W, q, axis=1), color="tab:blue", alpha=al, label=f"P{q}")
    ax[0, 1].plot(x, np.nanpercentile(W, 90, axis=1), color="tab:blue", ls="--", label="P90")
    ax[0, 1].set_title("A 剩零：財富分位數"); ax[0, 1].set_ylim(0, 25); ax[0, 1].legend(); ax[0, 1].set_xlabel("年齡")
    for k, col in zip(pols, ("tab:blue", "tab:green", "tab:red")):
        ax[1, 0].hist(np.clip(res[k]["bq"], 0, 30), bins=40, alpha=.45, label=k, color=col)
    ax[1, 0].set_title("死亡時留下的財富分布（>30 併入最右）"); ax[1, 0].legend(); ax[1, 0].set_xlabel("遺產（年收入倍數）")
    ax[1, 1].plot(x, [enjoyment(base, a) for a in x], color="tab:orange")
    ax[1, 1].set_title("體驗價值權重 = 享受能力 × 記憶紅利"); ax[1, 1].set_xlabel("年齡")
    plt.tight_layout(); plt.savefig("die_with_zero_results.png", dpi=130)
    print("\n圖已存：die_with_zero_results.png")

if __name__ == "__main__":
    main()
