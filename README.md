# Die with Zero 生命週期模型（台灣校準）

繁體中文 | [English](README.en.md)

> **聲明：本專案僅供研究與教學，不構成投資、保險或退休規劃建議。** 模型輸出的「最適消費」「年金化比例」是在下列假設下的數學結果，不是對任何個人的建議。

## 研究問題

把 Bill Perkins《Die with Zero》的理念寫成可計算的模型：如果目標是一生「體驗效用」最大化、而不是留下最多財富，那麼在長壽風險、市場風險、醫療與長照支出都存在時，最適的消費路徑、年金化比例與股票比重長什麼樣子？和 4% 法則這類固定規則相比，差多少？

## 方法

- 向後歸納（動態規劃），狀態為（年齡、財富；長照版再加是否失能），決策為（當年消費、股票比重；65 歲時的年金化比例）。
- 報酬用固定隨機情境（common random numbers）；也用歷史報酬（台灣 TWSE、JST 長期資料）做敏感度。
- 死亡率用內政部 113 年簡易生命表，85 歲以上以 Gompertz 外推。
- 金額單位為「工作期年收入」。
- 核心模型檔：
  - [die_with_zero_model.py](die_with_zero_model.py)：基本模型（體驗效用、記憶紅利、遺產權重、Gompertz 死亡率）
  - [die_with_zero_annuity.py](die_with_zero_annuity.py)：65 歲可買終身實質年金
  - [die_with_zero_ltc.py](die_with_zero_ltc.py)：長照失能狀態
  - 其餘 `*.py` 是各章節的實驗、診斷與穩健性檢查腳本，章節對應見 [REPRODUCE.md](REPRODUCE.md) 的表格。

## 新台幣版與儀表板

用主計總處 114 年各年齡層消費回推參數，金額改以新台幣表示，並附瀏覽器儀表板（輸入變數即時重算）：見 [docs/ntd_dashboard.md](docs/ntd_dashboard.md)，儀表板檔案在 [dashboard/](dashboard/)（單檔版 `dashboard/dwz_dashboard.html`）。

## 主要結論

完整報告：[中文版](docs/report.zh-TW.md)（原文，對帳工具讀這份）、[English translation](docs/report.md)（IMRaD 格式，含方法、結果、限制）。摘要如下，數字與條件以報告為準。

書的主張「有條件地成立」，依全域敏感度（150 組隨機參數）分三級：

- **穩健**：剩零在同一效用下仍優於最佳化的基準規則，等價年消費差都為正，中位數約 5.2%（[run_sens_global_ce.txt](run_sens_global_ce.txt)）。「福利高於 4% 法則」本身是模型內一致性，不是對真實世界的驗證。
- **有條件**：年金化比例與耗盡率差距，主要取決於風險趨避 gamma 與最低生活消費。公平價年金在 22 年樣本，gamma 1、2、4 的年金化比例約 2%、31%、68%（[run_verify_summary_fixalpha.txt](run_verify_summary_fixalpha.txt)）。
- **需要較極端參數**：淨資產高峰在 45–60 歲、提早給子女。

另外：醫療自付讓耗盡率升 7 到 11 個百分點；長照失能讓 gamma=2 的年金化比例下降（成因未驗證）；「股票實質報酬 5%」是偏悲觀的設定，不是中性設定。

**報告尚未經外部同儕審查，也不是對任何個人的建議。**

## 怎麼開始

```powershell
pip install -r requirements.txt
python -X utf8 run_all.py --list              # 列出所有實驗與對應章節
python -X utf8 run_all.py --chapter 3.20      # 只跑一章（較快）
```

- 需要 Python 3.13、numpy／scipy／pandas／matplotlib（版本見 [requirements.txt](requirements.txt)）。
- 全部重跑要數小時，多進程腳本會吃滿 CPU；`merton_diag.py` 最密格點需約 19 GiB 記憶體。
- 輸出寫到 `rerun_out/`，不覆蓋既有的 `run_*.txt`。
- 重現性細節、無法一鍵重現的項目：[REPRODUCE.md](REPRODUCE.md)。
- **重跑驗證**：2026-12-02 在全新 clone＋新 venv（套件版本同 `requirements.txt`）重跑 38 個登記腳本並與 repo 內輸出比對。其餘腳本逐行相同，或僅多進程行序／計時不同；`convergence` 的「C 組」年金化比例行與舊輸出不同（舊檔為年金折現率修正前，已用重跑結果取代；報告 3.11 引用的耗盡率與福利差不受影響）；`merton_diag` 因第 5 組設定已移除（需約 19 GiB），輸出已重產。細節見 [REPRODUCE.md](REPRODUCE.md)。
- 缺少 `data/twse_taiex_tr_monthly.csv` 時，下列 10 個腳本無法重跑：`build_long_returns`、`test_gamma_health`、`test_annuity_load`、`book_claims_test`、`med_rerun`、`test_ltc`、`diag_ushape`、`diag_cmin`、`diag_med_ushape`、`convergence`。

## 哪些輸出檔算數

根目錄有許多 `run_*.txt`，是各腳本的輸出，也是報告數字的依據。同名的多個版本以最新者為準：

`*_fixltcF` ＞ `*_fixalpha` ＞ 無後綴。

同名的舊後綴檔屬修正前（年金折現率、長照年金公平價修正前），**不要引用**。詳見 [REPRODUCE.md](REPRODUCE.md) 與 [docs/reconcile.md](docs/reconcile.md)。

## 資料與授權

- **程式碼與原創文字**：MIT，見 [LICENSE](LICENSE)。
- **`data/` 內資料**來自內政部、主計總處、中央銀行與 JST Macrohistory Database，各有自己的使用條款，**不在 MIT 範圍內**。
  - JST（`data/jst/JSTdatasetR6.dta`）：CC BY-NC-SA 4.0，限非商業用途，須標示來源；引用格式見 [data/SOURCES.md](data/SOURCES.md)。
  - 臺灣證券交易所報酬指數：**不隨 repo 散布**（轉載需證交所同意）。`data/twse_taiex_tr_monthly.csv` 請依 [data/SOURCES.md](data/SOURCES.md) 自行重建；約 10 個腳本依賴它（清單見上）。
  - 來源與取得日見 [data/SOURCES.md](data/SOURCES.md)。使用或再散布前請自行確認各來源條款。

## 引用

見 [CITATION.cff](CITATION.cff)（GitHub 頁面右側的「Cite this repository」）。報告未經同儕審查，引用時請一併註明。

## 已知限制

- 報告的原件在 Claude Docs，[docs/report.zh-TW.md](docs/report.zh-TW.md) 是 2026-12-01 的匯出快照（2 張嵌入圖表以占位取代）；[docs/reconcile.md](docs/reconcile.md) 的對帳工具只保證報告數字出現在輸出檔，不保證模型正確。
- 單一理性家戶、已知死亡分布、固定效用函數形狀、不含稅制與制度變動。
- 結論對風險趨避係數、折現率、報酬水準等參數敏感，不要只看基準情境。
- 債券實質報酬只算票息（前一年底十年期公債殖利率減當年 CPI），不含價格波動，會低估債券風險。
- 兩個單一數字（勞保老年年金平均月給付、人均全年總薪資）由媒體報導轉述，未讀原始檔；醫療自付的年齡分布與成長率是假設，不是官方數據。
- `merton_diag.py` 最密格點設定（需約 19 GiB）已自腳本移除，現為 4 組設定；原「同一抽樣最佳比重」欄有符號錯誤，已由 `merton_same_sample.py` 補算。
- 未經外部同儕審查。
