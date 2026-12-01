"""
醫療自付支出校準（教育／研究用途，不構成投資建議）。官方來源：
  衛福部《中華民國 113 年國民醫療保健支出》（2026-02）：
    國民醫療保健支出 NHE 18,897 億元，平均每人 80,719 元 → 年中人口 ≈ 18,897 億 / 80,719 = 2,341 萬人；
    家庭部門（民眾自付，不含健保保險費）7,036 億元，占 NHE 37.2%。
  主計總處國情統計通報第 231 號（109 年資料）：
    65 歲以上占人口 15.7%、使用健保醫療費用 39.8%；0–14 歲 12.6%／5.4%；15–64 歲 71.7%／54.8%（45–64 為 30.0%，15–44 為 41.7%）。
    → 以健保使用比例做年齡相對係數：65+ 為 39.8/15.7 = 2.54 倍平均，15–64 為 54.8/71.7 = 0.76 倍。
  薪資單位：與先前相同，模型 1.0 = 114 年每人全年總薪資 760,632 元（媒體轉述）。
假設（官方資料沒有的部分）：
  1. 民眾自付的年齡分布假設跟健保使用的年齡分布成正比（自付含自費藥品、用品、器材，未必如此）。
  2. 65 歲後自付每年成長 k = 3%（官方只有 65+ 合計，沒有分齡）。
  3. 單年自付的隨機離散度 sigma：官方只有平均，沒有分布，是假設。
  4. 長期照護自付（長照支持服務與住宿式機構自付 388 億、家庭看護 698 億，報告附註）是否已含在 7,036 億，我沒有確認，所以另做「自付加倍」情境。
"""
import numpy as np

NHE_YI = 18897.0; NHE_PC = 80719.0; HH_YI = 7036.0
SALARY = 760632.0
POP65, USE65 = 15.7, 39.8
POP1564, USE1564 = 71.7, 54.8


def med_params(surv_table, k=0.03, retire=65, end=100):
    pop = NHE_YI * 1e8 / NHE_PC
    pc = HH_YI * 1e8 / pop                       # 每人每年自付（元）
    avg = pc / SALARY                            # 占年收入倍數
    rel65, rel_work = (USE65 / POP65), (USE1564 / POP1564)
    # 65 歲以上依生存人數加權的平均自付 = avg * rel65
    ages = np.arange(retire, end)
    lx = np.ones(len(ages))
    for i in range(1, len(ages)):
        lx[i] = lx[i - 1] * (1 - min(max(surv_table[ages[i - 1]], 0.0), 1.0))
    shape = np.exp(k * (ages - retire))
    m0 = avg * rel65 / float((lx * shape).sum() / lx.sum())
    return dict(per_capita_yuan=pc, avg_rel=avg, rel65=rel65, rel_work=rel_work,
                med_scale=m0, med_work=avg * rel_work, med_k=k)


if __name__ == "__main__":
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import calibrate_real as cr
    from die_with_zero_model import Params
    q, _, _ = cr.build_mortality(Params())
    r = med_params(q)
    print(f"每人每年民眾自付 {r['per_capita_yuan']:,.0f} 元 = 年收入的 {r['avg_rel']:.4f} 倍")
    print(f"相對係數：65+ {r['rel65']:.2f} 倍、15–64 歲 {r['rel_work']:.2f} 倍")
    print(f"med_work = {r['med_work']:.4f}（約 {r['med_work']*SALARY:,.0f} 元）；65 歲 med_scale = {r['med_scale']:.4f}"
          f"（約 {r['med_scale']*SALARY:,.0f} 元），每年成長 {r['med_k']:.0%}")
    for a in (65, 75, 85, 95):
        print(f"  {a} 歲平均自付 {r['med_scale']*np.exp(r['med_k']*(a-65)):.3f}（{r['med_scale']*np.exp(r['med_k']*(a-65))*SALARY:,.0f} 元）")
