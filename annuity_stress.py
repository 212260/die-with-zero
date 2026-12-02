"""Annuity pricing stress test (for education and research only; not investment advice). Exact solve, same setup as Section 3.3 (equity shifted to an arithmetic 5%, annuity replacement rate 0.30, late-life enjoyment floor 0.3).
  A. Loading grid: load = 0, 10%, 20%, 30%, 40%, 60%, 80%; gamma 1, 2, 4; 22-year and 54-year samples: average annuitization share among survivors to 65, and welfare gain (relative to no annuity at the same gamma).
  B. "Equivalent loading" of a lower discount rate and of mortality improvement: how much higher the price factor F is than the fair price when the pricing discount rate is 1 or 2 percentage points below the sample bond mean, or when the insurer assumes mortality improvement (2 or 5 extra years of life).
     Either a lower pricing discount rate or lower mortality raises F, which has the same effect as loading; so B is only converted into the load of A and is not re-solved.
  C. Break-even loading: the loading at which the welfare gain falls to 0 (annuitization share below 1%), linearly interpolated on the grid of A; values beyond the grid are shown as ">80%".
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from dataclasses import replace
import die_with_zero_model as M
import die_with_zero_annuity as ann
import long_sample as ls

SEEDS = (100, 101)
SAMPLES = ("短22年(2004-2025)", "長54年(1972-2025)")
LOADS = (0.0, 0.1, 0.2, 0.3, 0.4, 0.6, 0.8)
GAMMAS = (1.0, 2.0, 4.0)


def make(sample, g):
    return replace(ls.make(sample, "0.05"), gamma=g, health_floor=0.3)


def job(a):
    sample, g, load = a
    p = make(sample, g)
    if load is None:
        pol = M.DPPolicy(p, "dp")
        return (a, float(np.mean([M.simulate(p, pol, seed=s)["welfare"].mean() for s in SEEDS])), None)
    pol = ann.AnnuityPolicy(p, load, "a")
    rs = [ann.simulate_ann(p, pol, seed=s) for s in SEEDS]
    return (a, float(np.mean([r["welfare"].mean() for r in rs])), float(np.mean([r["alpha"].mean() for r in rs])))


def F_variants(sample):
    p = make(sample, 2.0)
    mb = float(p.hist[:, 1].mean() - 1)

    def F(rate, shift=0.0):
        f, s = 0.0, 1.0
        for k, a in enumerate(range(p.retire, p.end)):
            f += s / (1 + rate) ** k
            s *= M.surv(p, a, shift)
        return f
    f0 = F(mb)
    out = [("公平價（樣本債券平均 %.2f%%）" % (mb * 100), 0.0)]
    for d in (0.01, 0.02):
        out.append((f"定價折現率低 {d:.0%}", F(mb - d) / f0 - 1))
    for sh in (2.0, 5.0):
        out.append((f"保險公司假設死亡改善（多活 {sh:.0f} 年）", F(mb, sh) / f0 - 1))
    out.append(("兩者並用（折現率低 1%、多活 2 年）", F(mb - 0.01, 2.0) / f0 - 1))
    return mb, out


if __name__ == "__main__":
    tasks = [(sm, g, ld) for sm in SAMPLES for g in GAMMAS for ld in (None,) + LOADS]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = dict((r[0], r[1:]) for r in ex.map(job, tasks))
    print("== A. 加價格：65 歲存活者平均年金化比例｜福利增加（對同 gamma 無年金）==")
    be = {}
    for sm in SAMPLES:
        for g in GAMMAS:
            w0 = res[(sm, g, None)][0]
            cells, xs, ys = [], [], []
            for ld in LOADS:
                w, al = res[(sm, g, ld)]
                cells.append(f"{ld:.0%}: {al:.0%}／{w - w0:+.3f}")
                xs.append(ld); ys.append((al, w - w0))
            print(f"  {sm} gamma={g:.0f}  " + "；".join(cells))
            be[(sm, g)] = ys
    print("\n== B. 折現率與死亡率改善的等價加價（價格因子 F 比公平價高多少）==")
    for sm in SAMPLES:
        mb, out = F_variants(sm)
        print(f"  {sm}（債券平均 {mb:.2%}）")
        for name, eq in out:
            print(f"    {name}: 等價加價 {eq:+.1%}")
    print("\n== C. 損益兩平加價（年金化比例 <1% 的最小加價；格點內插到福利增加 = 0）==")
    for (sm, g), ys in be.items():
        z = next((LOADS[i] for i, (al, d) in enumerate(ys) if al < 0.01), None)
        wz = None
        for i in range(len(LOADS) - 1):
            if ys[i][1] > 0 >= ys[i + 1][1]:
                wz = LOADS[i] + (LOADS[i + 1] - LOADS[i]) * ys[i][1] / (ys[i][1] - ys[i + 1][1])
                break
        zs = f"{z:.0%}" if z is not None else ">80%"
        ws = f"{wz:.0%}" if wz is not None else ">80%"
        print(f"  {sm} gamma={g:.0f}: 年金化比例 <1% 的最小加價 {zs}；福利增加降到 0 的加價 {ws}")
