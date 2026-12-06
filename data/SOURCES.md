# 資料來源（取得日 2026-11-25）

| 檔案 | 內容 | 來源 |
|---|---|---|
| life113_total / male / female.csv | 113 年簡易生命表（全國）：各年齡死亡機率 qx、生存數 lx、平均餘命 ex；0–84 歲，85+ 為開放區間 | 內政部統計處「歷年簡易生命表」，113 年簡易生命表電子書（PDF，第 82–83 頁起的表 1） https://www.moi.gov.tw/cl.aspx?n=2952 |
| cpi_annual.csv | 歷年消費者物價指數與年增率（1971–2025） | 行政院主計總處《物價統計月報》第 670 期（115 年 10 月），歷年 CPI 表 https://ws.dgbas.gov.tw/001/Upload/464/relfile/10862/236767/pricebook.pdf |
| cbc_rates.csv | 十年期中央政府公債次級市場利率（年底，%） | 中央銀行利率統計 https://www.cbc.gov.tw/public/data/economic/statistics/key/interest-y.pdf （原資料來源：櫃買中心） |
| twse_taiex_tr_monthly.csv | 發行量加權股價報酬指數（含股利再投資）月底值，2002-01 起 | 臺灣證券交易所 API `https://www.twse.com.tw/rwd/zh/TAIEX/MFI94U` |
| tw_household_by_age_114.csv | 114 年（2025）家庭收支調查附表 3：平均每戶家庭收支按經濟戶長年齡組別分（戶數、每戶人數、所得、消費、醫療保健、儲蓄等）；65 歲以上僅一組；調查不含財富 | 行政院主計總處 https://www.stat.gov.tw/News_Content.aspx?n=3911&s=236589 （159-164.xls），由 tw_age_table.py 轉成 CSV |
| tw_household_by_quintile_114.csv | 114 年（2025）家庭收支調查統計表 6：平均每戶家庭收支按可支配所得五等分位組別分（每戶人數、可支配所得平均數與中位數、消費支出 13 大類與細項、儲蓄）；分位依可支配所得而非消費；無消費中位數；套裝旅遊以外沒有獨立的國外旅遊項目；取得日 2026-12-06 | 行政院主計總處《114 年家庭收支調查報告》（115 年 10 月）統計表 6，每戶人數取自附表 27 之 2025 列 https://ws.dgbas.gov.tw/001/Upload/466/ebook/ebook_387031/pdf/full.pdf |

## 醫療自付支出（calibrate_medical.py 直接引用，未建檔）

- 衛福部《中華民國 113 年國民醫療保健支出》（2026-02）：NHE 18,897 億元、平均每人 80,719 元；家庭部門自付 7,036 億元（不含健保保險費）。https://www.mohw.gov.tw/dl-99631-cfe880cf-a90b-4eba-b240-351bf8abfd75.html
- 主計總處國情統計通報第 231 號（110-12-06）：109 年 65 歲以上占人口 15.7%、使用健保醫療費用 39.8%；15–64 歲 71.7%／54.8%。
- 假設（非官方）：自付的年齡分布與健保使用成正比、65 歲後每年成長 3%、單年隨機離散度 sigma。

## 直接引用的單一數字（未建檔）

- 勞保老年年金平均每月給付 19,312 元（114 年）：勞保局統計，由媒體報導轉述，未讀原始檔。
- 114 年每人全年總薪資平均 760,632 元：主計總處薪資統計，由媒體報導轉述，未讀新聞稿原文。

## 注意事項

- cpi_annual.csv 的第二欄是指數值，基期為民國 110 年 = 100（2021 年值為 100.00）。
- 內政部 PDF 的 85 歲以上為開放區間（qx = 1），模型以 65–84 歲 Gompertz 外推 85–99 歲，並以官方 e65 檢驗。
- 債券實質報酬以「前一年底十年期公債殖利率 − 當年 CPI」近似，只算票息收益，不含價格波動，會低估債券的波動。

## 授權與再散布

| 資料 | 本 repo 是否附檔 | 授權／條件 |
|---|---|---|
| `jst/JSTdatasetR6.dta` | 是（原檔） | Jordà-Schularick-Taylor Macrohistory Database，版本 R.6，來源 https://www.macrohistory.net/database/ ，授權 CC BY-NC-SA 4.0。限非商業用途；須標示來源與授權、註明是否修改；改作版須以相同授權分享。本檔未修改。 |
| `twse_taiex_tr_monthly.csv` | **否**（已排除，`.gitignore`） | 證交所網站條款要求轉載須事先取得同意，故不隨 repo 散布。重建方法見下。 |
| `long_real_returns.csv` | 是（衍生） | 由 `build_long_returns.py` 用上述資料與主計總處 CPI、央行利率算出的年度實質報酬（衍生結果，非原始報價）。 |
| 主計總處 CPI、家庭收支 | 是 | 主計總處「政府網站資料開放宣告」（https://www.dgbas.gov.tw/cp.aspx?n=3605 ，2026-12-02 查閱）：著作權範圍採政府資料開放授權條款-第1版，可再製、改作、公開傳輸，使用時須註明出處；不含專利、商標、機關標誌，個資另依個資法，經特別聲明須同意者不在範圍內。 |
| 央行利率 | 是 | 央行「政府網站資料開放宣告」（https://www.cbc.gov.tw/tw/cp-307-36676-DE020-1.html ，2026-12-02 讀全文）：採政府資料開放授權條款-第1版，可重製、改作、公開傳輸，須註明出處；不含專利、商標、機關標誌，不得惡意變更資訊，不代表央行認可衍生物。原始資料來源為櫃買中心：其網站使用條款（https://www.tpex.org.tw/zh-tw/gtsm_disclaimer.html 第七條）要求引用須清楚註明來源並確保資料完整，且未針對公債殖利率另訂轉載條款；其已授權政府資料開放平臺公開之資料不在限制內。本 repo 的 `cbc_rates.csv` 取自央行網站的公開統計表（非直接取自櫃買中心）。 |
| 內政部生命表 | 是 | 內政部「政府網站資料開放宣告」（https://www.moi.gov.tw/cp.aspx?n=10954 ，2026-12-02 查閱）：無償、非專屬、得再授權，無須另取得授權，使用時須註明出處；頁面未寫「第1版」名稱，範圍限制與主計總處相同。 |

以上三項皆為「須註明出處」的開放利用，本 repo 已在上表與各檔來源欄保留出處。三個機關的宣告頁已讀原文；政府資料開放授權條款本身的正式全文（https://data.gov.tw/license ）未另行逐字核對。

### 重建 `twse_taiex_tr_monthly.csv`

1. 從證交所 API 逐月下載「發行量加權股價報酬指數」JSON，存成 `twrr_YYYYMM.json`（來源與端點見上表；請遵守證交所網站條款，勿高頻自動抓取）。
2. 執行 `python -X utf8 build_twse_csv.py <JSON 資料夾> data/twse_taiex_tr_monthly.csv`。
3. 缺這個檔時，`build_long_returns`、`test_gamma_health`、`test_annuity_load`、`book_claims_test`、`med_rerun`、`test_ltc`、`diag_ushape`、`diag_cmin`、`diag_med_ushape`、`convergence` 共 10 個腳本無法重跑。

### JST 引用

使用 JST 資料請引用（資料版本 R.6，取得日期 2026-11-25）：

- Jordà, Schularick, Taylor (2017), "Macrofinancial History and the New Business Cycle Facts," *NBER Macroeconomics Annual 2016*, vol. 31, University of Chicago Press.
- 報酬率欄位：Jordà, Knoll, Kuvshinov, Schularick, Taylor (2019), "The Rate of Return on Everything, 1870–2015," *Quarterly Journal of Economics*, 134(3), 1225–1298.

### 顯名聲明（政府資料開放授權條款第 1 版的義務）

條款全文（https://data.gov.tw/license ，2026-12-02 已讀）要求利用開放資料及其衍生物時，依附件格式明確標示提供機關；**未標示者視為自始未取得授權**。條款允許商業用途、可再轉授權，並與 CC BY 4.0 相容（條文只寫單向：依 CC BY 4.0 利用即視為符合本條款）。本 repo 的標示如下，再散布或引用 `data/` 內資料請保留：

- 內政部統計處，2025，113 年簡易生命表，依政府資料開放授權條款公眾釋出（https://data.gov.tw/license ）。
- 行政院主計總處，2025–2026，物價統計月報（歷年消費者物價指數）、114 年家庭收支調查附表，依政府資料開放授權條款公眾釋出（https://data.gov.tw/license ）。
- 中央銀行，2026，十年期中央政府公債次級市場利率，依政府資料開放授權條款公眾釋出（https://data.gov.tw/license ）。

注意：免責與停止提供條款：提供機關不保證資料正確，也可能停止提供；因不當利用造成損害，使用者須自負責任。本 repo 為研究用途，數字僅供參考。
