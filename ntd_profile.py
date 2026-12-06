"""
Builds the NT$ age profile used by the NT$ version of the model and by the dashboard (for education and research only; not investment advice).

Input : data/tw_household_by_age_114.csv (DGBAS ROC 114 household survey, by age of household head),
        data/tw_household_by_quintile_114.csv, data/life113_{total,male,female}.csv
Output: data/tw_ntd_profile.csv  (single-age profile, per equivalent adult, NT$/year, ages 25-99)
        dashboard/data.js        (same numbers as a JS object for the dashboard)
Method:
  - household totals are converted to a per-person amount with the equivalence scale  n**0.5  (n = persons per household)
  - group values are placed at group midpoints and linearly interpolated to single ages; 65+ is a single group, kept flat
  - income profile = (disposable income - property income) per equivalent adult, normalised to mean 1 over ages 30-64 (includes imputed rent, transfers; excludes returns on wealth)
  - essentials floor = quintile-1 spending on food, clothing, housing, furnishings, transport, communications per equivalent adult
Caveats: head-of-household age is a proxy for individual age; cross-section, not a cohort; the survey has no wealth.
"""
import os, json, csv
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
AGES = np.arange(25, 100)
MID = {"未滿30歲": 27.0, "30-34歲": 32.0, "35-39歲": 37.0, "40-44歲": 42.0, "45-54歲": 49.5, "55-64歲": 59.5, "65歲及以上": 72.0}
EQ = 0.5


def load():
    a = pd.read_csv(os.path.join(D, "tw_household_by_age_114.csv"), index_col=0)
    q = pd.read_csv(os.path.join(D, "tw_household_by_quintile_114.csv"), index_col=0)
    return a, q


def interp(xs, ys):
    return np.interp(AGES, xs, ys)


def build():
    a, q = load()
    groups = list(MID)
    xs = [MID[g] for g in groups]
    n = a.loc["平均每戶人數", groups].astype(float).values
    eq = n ** EQ
    per = lambda item: a.loc[item, groups].astype(float).values / eq
    out = {}
    cons_g, disp_g, sav_g, med_g = per("消費支出"), per("可支配所得(平均數)"), per("儲蓄"), per("醫療保健")
    emp = a.loc["平均每戶就業人數", groups].astype(float).values
    wage_g = (a.loc["受僱人員報酬", groups].astype(float).values + a.loc["產業主所得", groups].astype(float).values) / emp
    # 65+ is a single group: keep flat beyond its midpoint-ish by anchoring 65 and 99 at the group value
    def prof(vals, flat65=True):
        x = xs[:-1] + [65.0, 99.0]
        y = list(vals[:-1]) + [vals[-1], vals[-1]]
        # blend: group 55-64 mid 59.5 -> 65 value is reached at 65 (step is the data's resolution)
        return np.interp(AGES, x, y)
    out["consumption"] = prof(cons_g)
    out["disp_income"] = prof(disp_g)
    out["saving"] = prof(sav_g)
    out["medical"] = prof(med_g)
    prop_g = per("財產所得收入")
    na_g = disp_g - prop_g                       # non-asset income = disposable income minus property income (avoid double counting returns)
    out["property_income"] = prof(prop_g)
    out["nonasset_income"] = prof(na_g)
    work = (AGES >= 30) & (AGES <= 64)
    out["income_mean"] = float(out["nonasset_income"][work].mean())
    out["income_shape"] = out["nonasset_income"] / out["income_mean"]
    out["ret_income"] = float(na_g[-1])
    out["wage_mean"] = float((np.interp(AGES, xs[:-1], wage_g[:-1]))[work].mean())
    # essentials floor, quintile 1
    ess_items = ["食品及非酒精飲料", "衣著鞋襪", "居住、水電瓦斯及其他燃料", "家具設備及家務維護", "運輸", "資訊及通訊"]
    q1 = "第1組(最低20%)"
    n1 = float(q.loc["平均每戶人數", q1])
    ess = float(sum(q.loc[i, q1] for i in ess_items)) / n1 ** EQ
    out["cmin_q1"] = ess
    out["q1_cons_eq"] = float(q.loc["消費支出", q1]) / n1 ** EQ
    # quintile table (per equivalent adult)
    quint = {}
    for g in q.columns[1:]:
        nn = float(q.loc["平均每戶人數", g]); e = nn ** EQ
        quint[g] = dict(n=nn, disp=float(q.loc["可支配所得(平均數)", g]) / e, cons=float(q.loc["消費支出", g]) / e,
                        med=float(q.loc["醫療保健", g]) / e, sav=float(q.loc["儲蓄", g]) / e)
    out["quintile"] = quint
    group_obs = {g: dict(age=MID[g], n=float(n[i]), cons=float(cons_g[i]), disp=float(disp_g[i]), sav=float(sav_g[i]),
                         med=float(med_g[i]), wage=float(wage_g[i]) if i < len(groups) - 1 else None)
                 for i, g in enumerate(groups)}
    out["groups"] = group_obs
    return out


def mortality():
    tabs = {}
    for k in ("total", "male", "female"):
        rows = list(csv.DictReader(open(os.path.join(D, f"life113_{k}.csv"), encoding="utf-8")))
        q = {int(r["age"]): float(r["qx"]) for r in rows}
        ages = np.arange(65, 85)
        slope, icpt = np.polyfit(ages, np.log([q[a] for a in ages]), 1)
        for a in range(85, 101):
            q[a] = min(0.9999, float(np.exp(icpt + slope * a)))
        tabs[k] = [q[a] for a in range(25, 100)]
    return tabs


def main():
    o = build()
    df = pd.DataFrame({"age": AGES, "consumption": o["consumption"], "disp_income": o["disp_income"], "saving": o["saving"],
                       "medical": o["medical"], "property_income": o["property_income"], "nonasset_income": o["nonasset_income"], "income_shape": o["income_shape"]})
    df.round(3).to_csv(os.path.join(D, "tw_ntd_profile.csv"), index=False, encoding="utf-8")
    print("== 每位成人等值（戶數值 ÷ 人數^0.5）、新台幣/年 ==")
    print(f"{'年齡層':<10}{'人數/戶':>8}{'消費':>10}{'可支配':>10}{'儲蓄':>10}{'醫療':>9}{'薪資/就業者':>13}   {'消費/月':>8}")
    for g, v in o["groups"].items():
        w = f"{v['wage']:>13,.0f}" if v["wage"] else f"{'-':>13}"
        print(f"{g:<10}{v['n']:>8.2f}{v['cons']:>10,.0f}{v['disp']:>10,.0f}{v['sav']:>10,.0f}{v['med']:>9,.0f}{w}   {v['cons']/12:>8,.0f}")
    print(f"\n非資產所得（可支配所得扣財產所得）30–64 歲平均 = {o['income_mean']:,.0f}；65+ = {o['ret_income']:,.0f}（比值 {o['ret_income']/o['income_mean']:.2f}）")
    print(f"30–64 歲平均薪資（每就業者，含產業主所得）= {o['wage_mean']:,.0f}")
    print(f"第 1 分位必要性支出（食衣住行通訊，不含醫療）= {o['cmin_q1']:,.0f} 元/年（{o['cmin_q1']/12:,.0f} 元/月）；其總消費 {o['q1_cons_eq']:,.0f}")
    print("\n== 可支配所得五分位（每位成人等值，元/年）==")
    for g, v in o["quintile"].items():
        print(f"{g:<14}人數 {v['n']:.2f}  可支配 {v['disp']:>9,.0f}  消費 {v['cons']:>9,.0f}  儲蓄 {v['sav']:>9,.0f}  儲蓄率 {v['sav']/v['disp']:6.1%}")
    # cumulative survey saving as an empirical 'accumulated saving' check (flow only)
    s = o["saving"]; cum = np.cumsum(s[(AGES >= 30) & (AGES <= 64)])
    print(f"\n橫斷面儲蓄累加（30→64 歲，不含報酬、資本利得、房產）= {cum[-1]:,.0f} 元；平均每年 {s[(AGES>=30)&(AGES<=64)].mean():,.0f}")
    os.makedirs(os.path.join(HERE, "dashboard"), exist_ok=True)
    js = dict(ages=AGES.tolist(), profile={k: np.round(o[k], 4).tolist() for k in ("consumption", "disp_income", "saving", "medical", "property_income", "nonasset_income", "income_shape")},
              income_mean=o["income_mean"], ret_income=o["ret_income"], wage_mean=o["wage_mean"], cmin_q1=o["cmin_q1"], quintile=o["quintile"], groups=o["groups"], qx=mortality())
    with open(os.path.join(HERE, "dashboard", "data.js"), "w", encoding="utf-8") as f:
        f.write("// generated by ntd_profile.py from DGBAS ROC 114 household survey and MOI ROC 113 life table\nconst DWZ_DATA = ")
        json.dump(js, f, ensure_ascii=False)
        f.write(";\n")
    print("已寫入 data/tw_ntd_profile.csv、dashboard/data.js")


if __name__ == "__main__":
    main()
