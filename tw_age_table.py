"""
Saves DGBAS "ROC Year 114 Household Income and Expenditure Survey Report", Appendix Table 3 (average household income and expenditure per household by age group of the household head; unit: NT$; ROC year 114 = 2025)
as CSV, and computes per-person averages, the saving rate, and health-care spending as a share of consumption. For education and research only; not investment advice.
Source: https://www.stat.gov.tw/News_Content.aspx?n=3911&s=236589 (159-164.xls).
Note: the survey does not include wealth; disposable income includes imputed rent for owner-occupied housing; there is only one group, "65 and over", so it cannot be split into 65-74 / 75+.
"""
import os, sys, csv
import pandas as pd

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "tw_household_by_age_114.csv")
AGES = ["總平均", "未滿30歲", "30-34歲", "35-39歲", "40-44歲", "45-54歲", "55-64歲", "65歲及以上"]
KEEP = ["家庭戶數", "平均每戶人數", "平均每戶成年人數", "平均每戶就業人數", "所得收入總計(平均數)", "受僱人員報酬", "產業主所得",
        "財產所得收入", "自用住宅設算租金收入", "經常移轉收入", "從私人", "從政府", "社會保險受益", "消費支出", "醫療保健",
        "休閒、運動與文化", "餐廳及住宿", "保險及金融服務", "可支配所得(平均數)", "可支配所得(中位數)", "儲蓄"]

df = pd.read_excel(SRC, header=None)
rows = {}
for _, r in df.iterrows():
    lab = str(r[0]).replace("　", "").replace(" ", "")
    lab = lab.lstrip("0123456789.()一二三四五六七八九十、").strip()
    vals = [r[j] for j in range(1, 9)]
    try:
        nums = [float(v) for v in vals]
    except Exception:
        continue
    for k in KEEP:
        if lab.startswith(k) and k not in rows:
            rows[k] = nums
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["item"] + AGES)
    for k in KEEP:
        if k in rows:
            w.writerow([k] + rows[k])
print("已寫入", OUT, "項目數", len(rows))
g = lambda k: rows[k]
print(f"{'':<14}" + "".join(f"{a:>10}" for a in AGES))
def line(name, vals, fmt="{:>10,.0f}"):
    print(f"{name:<14}" + "".join(fmt.format(v) for v in vals))
line("戶數", g("家庭戶數"))
line("每戶人數", g("平均每戶人數"), "{:>10.2f}")
line("消費/戶", g("消費支出"))
line("消費/人", [c / n for c, n in zip(g("消費支出"), g("平均每戶人數"))])
line("消費/成人", [c / n for c, n in zip(g("消費支出"), g("平均每戶成年人數"))])
line("可支配/戶", g("可支配所得(平均數)"))
line("儲蓄/戶", g("儲蓄"))
line("儲蓄率%", [100 * s / d for s, d in zip(g("儲蓄"), g("可支配所得(平均數)"))], "{:>10.1f}")
line("醫療/戶", g("醫療保健"))
line("醫療/人", [m / n for m, n in zip(g("醫療保健"), g("平均每戶人數"))])
line("醫療占消費%", [100 * m / c for m, c in zip(g("醫療保健"), g("消費支出"))], "{:>10.1f}")
line("休閒文化/人", [m / n for m, n in zip(g("休閒、運動與文化"), g("平均每戶人數"))])
line("私人移轉收入", g("從私人"))
line("社保受益", g("社會保險受益"))
line("財產所得", g("財產所得收入"))
base = 6
print("65+ 對 55–64：消費/戶 %.2f、消費/人 %.2f、可支配/戶 %.2f、醫療/人 %.2f" % (
    g("消費支出")[7] / g("消費支出")[base],
    (g("消費支出")[7] / g("平均每戶人數")[7]) / (g("消費支出")[base] / g("平均每戶人數")[base]),
    g("可支配所得(平均數)")[7] / g("可支配所得(平均數)")[base],
    (g("醫療保健")[7] / g("平均每戶人數")[7]) / (g("醫療保健")[base] / g("平均每戶人數")[base])))
print("65+ 醫療/人 對全體每人：%.2f" % ((g("醫療保健")[7] / g("平均每戶人數")[7]) / (g("醫療保健")[0] / g("平均每戶人數")[0])))
print("65+ 人口占（以戶數×人數）：%.1f%%" % (100 * g("家庭戶數")[7] * g("平均每戶人數")[7] / (g("家庭戶數")[0] * g("平均每戶人數")[0])))
