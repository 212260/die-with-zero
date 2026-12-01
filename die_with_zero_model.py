"""
Die with Zero 生命週期模型（教育／研究用途，不構成投資建議）

把《Die with Zero》的理念寫成可計算的模型：
  1. 目標是一生「體驗效用」最大化，不是留下最多財富
  2. 體驗的價值隨年齡改變（健康／體力衰退）            -> enjoyment(age)
  3. 記憶紅利：愈早花在體驗上，後半生回報愈久          -> memory dividend
  4. 遺產／提早給予的價值可調（b=0 即「剩零」）          -> bequest weight b
  5. 長壽風險與市場風險要被處理（否則花到剩零不可行）    -> Gompertz 死亡率 + 隨機報酬
單位：所有金額以「工作期年收入」為 1。報酬為實質報酬。

方法：向後歸納（動態規劃），狀態 = (年齡, 財富)，
      決策 = (今年消費, 股票比重)，報酬用固定隨機情境（common random numbers）。
"""
import numpy as np
from dataclasses import dataclass

@dataclass
class Params:
    start: int = 30
    retire: int = 65
    end: int = 100               # 年齡 end 時必定死亡
    w0: float = 0.5              # 起始財富（年收入倍數）
    income: float = 1.0          # 工作期收入
    pension: float = 0.4         # 退休後年金／社會保險（實質、終身）
    cmin: float = 0.25           # 最低生活保障消費
    beta: float = 0.98           # 時間偏好
    A: float = 2.0               # 效用位移（讓「活著」的效用為正）
    gamma: float = 1.0           # 相對風險趨避係數（1 = log；越大越怕消費波動、越想平滑）
    b: float = 0.0               # 遺產效用權重（0 = 剩零）
    memory: float = 0.30         # 記憶紅利：起始年輕時體驗權重多加 30%，線性遞減到 0
    health_mid: float = 72.0     # 享受能力衰退的中點年齡
    health_scale: float = 8.0
    health_floor: float = 0.30   # 老年享受能力下限
    mort_mode: float = 86.0      # Gompertz 眾數（約對應台灣平均餘命附近）
    mort_disp: float = 9.5
    mu_e: float = 0.05           # 股票實質報酬（年）
    sd_e: float = 0.17
    mu_b: float = 0.010          # 債券實質報酬
    sd_b: float = 0.05
    corr: float = 0.0
    nW: int = 160
    wmax: float = 80.0
    nC: int = 60
    nS: int = 120                # 報酬情境數
    e_grid: tuple = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
    exact_hist: bool = False     # True：求解時直接用全部歷史報酬等權重（不抽樣），消除求解雜訊
    solve_seed: int = 0          # 求解時抽報酬情境的隨機種子（換種子可檢查結果是否只是雜訊）
    surv_table: object = None   # 官方生命表：dict {年齡: 死亡機率 qx}；None = 用 Gompertz 假設
    med_scale: float = 0.0       # 醫療自付：65 歲時的年支出（年收入倍數）；0 = 不含醫療支出
    med_k: float = 0.03          # 65 歲後醫療自付每年成長率（假設）
    med_work: float = 0.0        # 工作期醫療自付（年收入倍數）
    med_sigma: float = 0.0       # 醫療自付的對數常態離散度（平均保持不變）；0 = 不含隨機衝擊
    med_n: int = 5               # 醫療衝擊的 Gauss-Hermite 離散點數（求解用）
    med_discrete_sim: bool = False  # True：模擬時也用離散點抽衝擊（檢驗求解／模擬一致性）
    ltc_cost: float = 0.0        # 失能時每年照護費用（年收入倍數）；0 = 不含長照失能
    ltc_mort: float = 2.0        # 失能者死亡危險率倍數（假設）
    ltc_qol: float = 1.0         # 失能者享受能力倍數（1 = 只看財務影響；假設）
    ltc_h0: float = 0.0          # 65 歲時每年失能發生機率（由 calibrate_ltc 校準）
    ltc_k: float = 0.08          # 發生機率隨年齡的指數成長（假設）
    house_h: float = 0.0         # 房產淨值（年收入倍數），在 house_age 歲年初一次轉成現金（縮小居住、以房養老）；0 = 無
    house_age: int = 75
    gift_on: bool = False        # True：在贈與窗口內每年可把比例 s 的財富贈與子女（規則 5）
    birth_age: float = 32.0      # 子女出生時父母年齡（假設）
    gift_c_lo: float = 26.0      # 贈與窗口：子女年齡下限（書摘要：26–35 歲）
    gift_c_hi: float = 35.0      # 贈與窗口：子女年齡上限
    gift_b: float = 0.3          # 贈與／遺產的利他權重 b_g（與 b 同尺度）
    gift_boost: float = 0.5      # 子女年輕時多領到的錢價值多 boost 倍（子女 26 歲以前最大，45 歲以後為 0）；假設
    gift_grid: tuple = (0.0, 0.05, 0.1, 0.2, 0.3, 0.5)
    hist: object = None          # 歷史實質報酬 ndarray [n,2]=(股票毛報酬, 債券毛報酬)；None = 用對數常態假設

def income(p, a):
    return p.income if a < p.retire else p.pension

def med_mean(p, a):
    """年齡 a 的平均醫療自付（年收入倍數）"""
    if p.med_scale <= 0:
        return 0.0
    return p.med_work if a < p.retire else p.med_scale * float(np.exp(p.med_k * (a - p.retire)))

def med_nodes(p):
    """醫療衝擊的離散化：倍數（平均 1）與機率"""
    if p.med_sigma <= 0:
        return np.array([1.0]), np.array([1.0])
    z, w = np.polynomial.hermite_e.hermegauss(p.med_n)
    w = w / w.sum()
    mult = np.exp(p.med_sigma * z - p.med_sigma ** 2 / 2)
    mult = mult / float((w * mult).sum())
    return mult, w

def enjoyment(p, a):
    """享受能力 × 記憶紅利權重"""
    health = p.health_floor + (1 - p.health_floor) / (1 + np.exp((a - p.health_mid) / p.health_scale))
    mem = 1.0 + p.memory * (1 - (a - p.start) / (p.end - p.start))
    return health * mem

def surv(p, a, shift=0.0):
    """從年齡 a 活到 a+1 的機率（Gompertz）"""
    if p.surv_table is not None:
        q = min(max(p.surv_table[a], 0.0), 1.0)
        return float((1.0 - q) ** np.exp(-shift / p.mort_disp))   # shift 年 ≈ 危險率等比例縮小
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
    """子女在 child_age 歲收到錢的價值倍數：26 歲以前 1+boost，45 歲以後 1（線性遞減）"""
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
    Wg = p.wmax * np.linspace(0, 1, p.nW) ** 2.5
    ages = np.arange(p.start, p.end)
    fr = np.linspace(0, 1, p.nC)
    V = bequest(p, Wg)                      # 年齡 end 的價值
    cpol = np.zeros((len(ages), p.nW))
    epol = np.zeros((len(ages), p.nW))
    gpol = np.zeros((len(ages), p.nW))
    use_med = p.med_scale > 0
    mult, wts = med_nodes(p)
    for ia in range(len(ages) - 1, -1, -1):
        a = ages[ia]
        X = Wg.copy() if use_med else Wg + income(p, a)    # 醫療模式：狀態是付完醫療後的手頭現金
        avail = np.maximum(X - p.cmin, 0.0)
        c = p.cmin + fr[None, :] * avail[:, None]          # [W, C]
        S = np.maximum(X[:, None] - c, 0.0)
        flow = enjoyment(p, a) * util(p, c)
        s = surv(p, a)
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

# ---------- 策略 ----------
class DPPolicy:
    def __init__(self, p, name):
        self.p, self.name = p, name
        self.Wg, self.ages, self.cpol, self.epol = solve(p)
        self.gpol = solve.last_gpol
        self.cash_state = p.med_scale > 0     # True：act 的輸入是付完醫療後的手頭現金
    def act(self, a, W, st):
        ia = a - self.p.start
        return np.interp(W, self.Wg, self.cpol[ia]), np.interp(W, self.Wg, self.epol[ia])

class RuleOfThumb:
    """傳統做法：工作期存 15%，60% 股票；65 歲起每年提領 65 歲時財富的 4%（實質固定）"""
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

# ---------- 模擬 ----------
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
        Wn = S * (e * Re + (1 - e) * Rb)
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
    # 圖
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
