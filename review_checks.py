"""
代碼審查員疑似問題的量化檢查（教育／研究用途，不構成投資建議）。22 年樣本、股票 5%、官方平均醫療、精確求解、年金替代率 0.30。
  T1 年金 alpha 平均被 65 歲前死亡者稀釋？（死者財富 0，alpha=0 仍被平均）
  T2 alpha=1 時 W=0，耗盡率判定把「有終身年金的人」也算耗盡
  T4 效用位移 A=2 對 gamma>=2 會讓 cmin 附近的效用為負（活著比死亡差）：把 A 調到使 util(cmin)>0 再比
  T5 JST 平移後毛報酬是否出現 <=0；17 國合併樣本的抽樣種子敏感度
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import die_with_zero_model as M
import die_with_zero_annuity as ann
import num_validation as nv
import jst_returns as jr

SEED = 100


def ann_stats(p, tag):
    pol = ann.AnnuityPolicy(p, 0.0, "a")
    r = ann.simulate_ann(p, pol, seed=SEED)
    # 2026-11-27 之後 simulate_ann 的 alpha 只含 65 歲存活者（先前的輸出 run_review_checks.txt 是修正前、含死者的版本）
    a65 = r["alive65"]; al = np.zeros(len(a65)); al[a65] = r["alpha"]
    full = al >= 0.95
    ex = r["exhausted"]
    return dict(tag=tag, alpha_all=float(al.mean()), alpha_alive=float(al[a65].mean()), alive65=float(a65.mean()),
                full_share=float(full[a65].mean()), ex_all=float(ex.mean()), ex_alive=float(ex[a65].mean()),
                ex_nonfull=float(ex[a65 & ~full].mean()), ex_full=float(ex[a65 & full].mean()) if (a65 & full).any() else float("nan"))


def job_ann(g):
    p = replace(nv.base(), gamma=g)
    return ("ann", g, ann_stats(p, f"gamma={g}"))


def job_A(g):
    p0 = replace(nv.base(), gamma=g)
    u_min = float(M.util(replace(p0, A=0.0), p0.cmin))
    Abig = 0.5 - u_min if u_min < 0.5 else p0.A
    out = {"A_big": Abig, "util_cmin_A2": float(M.util(p0, p0.cmin))}
    for lab, A in (("A=2", p0.A), ("A大", Abig)):
        p = replace(p0, A=A)
        pol = M.DPPolicy(p, "dp"); r = M.simulate(p, pol, seed=SEED); q = M.simulate(p, M.RuleOfThumb(p), seed=SEED)
        s = ann_stats(p, lab)
        out[lab] = dict(ex_dp=float(r["exhausted"].mean()), ex_rule=float(q["exhausted"].mean()),
                        bq_dp=float(r["bq"].mean()), alpha_alive=s["alpha_alive"], full_share=s["full_share"])
    return ("A", g, out)


def jst_pool(name, rs, level):
    d = jr.load()
    s = d[(d.year >= 1950) & (d.year <= 2020)] if "1950" in name else d[(d.year >= 1900) & (d.year <= 2020)]
    s = s.sample(300, random_state=rs)
    arr = np.column_stack([s.re.values, s.rb.values])
    return jr.make(arr, level), arr


def job_jst(a):
    name, rs = a
    p, arr = jst_pool(name, rs, "0.05")
    pol = M.DPPolicy(p, "dp"); r = M.simulate(p, pol, seed=SEED); q = M.simulate(p, M.RuleOfThumb(p), seed=SEED)
    pg = replace(p, gamma=2.0); s = ann_stats(pg, "g2")
    return ("jst", a, dict(ex_dp=float(r["exhausted"].mean()), ex_rule=float(q["exhausted"].mean()),
                           dw=float(r["welfare"].mean() - q["welfare"].mean()), alpha_alive=s["alpha_alive"],
                           eq_mean=float(arr[:, 0].mean()), eq_min_shifted=float(p.hist[:, 0].min()), n_neg=int((p.hist[:, 0] <= 0).sum())))


def run(t):
    return {"ann": job_ann, "A": job_A, "jst": job_jst}[t[0]](t[1])


if __name__ == "__main__":
    # T5a：各樣本平移後最小毛報酬
    d = jr.load()
    print("== T5a. 平移到 5% 後股票毛報酬最小值（<=0 代表有不合理的負財富乘數）==")
    for nm in ["USA", "UK", "Japan", "Germany", "17國1950-2020", "17國1900-2020"]:
        arr = jr.sample(d, nm)
        for lv in ("原始", "0.05"):
            p = jr.make(arr, lv)
            print(f"  {nm:<14} {lv:<4} 最小毛報酬 {p.hist[:,0].min():.3f}，<=0 的年數 {(p.hist[:,0] <= 0).sum()}，債券最小 {p.hist[:,1].min():.3f}")
    tasks = [("ann", 1.0), ("ann", 2.0), ("ann", 4.0), ("A", 2.0), ("A", 4.0)] + \
            [("jst", (nm, rs)) for nm in ("17國1950-2020", "17國1900-2020") for rs in (1, 2, 3, 4)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(run, tasks))
    print("\n== T1/T2. 年金：alpha 平均是否被稀釋；alpha=1 的耗盡率判定 ==")
    for k, g, v in res:
        if k == "ann":
            print(f"  {v['tag']}: 65歲存活 {v['alive65']:.1%} | alpha 全部平均 {v['alpha_all']:.1%}，65歲存活者平均 {v['alpha_alive']:.1%} | "
                  f"alpha>=0.95 者 {v['full_share']:.1%} | 耗盡率 全部 {v['ex_all']:.1%}／65歲存活者 {v['ex_alive']:.1%}／"
                  f"排除全買年金者 {v['ex_nonfull']:.1%}／全買年金者 {v['ex_full']:.1%}")
    print("\n== T4. 效用位移 A：A=2（原） vs 使 util(cmin)>0 ==")
    for k, g, v in res:
        if k == "A":
            print(f"  gamma={g}: util(cmin) 在 A=2 時 {v['util_cmin_A2']:+.2f}；A 大 = {v['A_big']:.2f}")
            for lab in ("A=2", "A大"):
                x = v[lab]
                print(f"    {lab:<4}: 剩零耗盡率 {x['ex_dp']:.1%}、4% 法則 {x['ex_rule']:.1%}、平均遺產 {x['bq_dp']:.2f} | 年金化（65歲存活者）{x['alpha_alive']:.1%}、全買 {x['full_share']:.1%}")
    print("\n== T5b. 17 國合併樣本的抽樣種子敏感度（平移到 5%）==")
    for k, a, v in res:
        if k == "jst":
            print(f"  {a[0]:<14} random_state={a[1]}: 剩零耗盡率 {v['ex_dp']:.1%}、4% 法則 {v['ex_rule']:.1%}、福利差 {v['dw']:+.2f}、gamma=2 年金化 {v['alpha_alive']:.0%} "
                  f"| 原始股票算術 {v['eq_mean']:.1%}，平移後最小毛報酬 {v['eq_min_shifted']:.3f}")
