# 報告數字對帳工具

把報告（Claude Docs 的 IMRaD 報告）裡的數字，對照程式輸出檔 `run_*.txt`，找出對不上或疑似舊值的地方。
僅供研究與教學，不構成投資建議。

## 準備：匯出報告

對帳腳本讀的是匯出的文字檔，不是 Docs 本身。

- 全域與年金對帳、正文逐句綁定：匯出格式選 `text`（正文）或 `markdown`（表格逐列綁定需要 markdown，才有 `|` 表格）。
- Docs 匯出要用分頁（tab）的 id，不是節點 id。回傳是 base64（`data.bytes_b64`），用 Python 以 utf8 解碼後存成 `report_export.txt`／`report_export.md`。
- 用完請刪掉匯出檔。

## 腳本一覽

| 腳本 | 做什麼 | 用法 | 輸出 |
| --- | --- | --- | --- |
| `reconcile_report.py` | 全域對帳：報告每個數字（小數或帶 %）是否出現在任一 `run_*.txt`；同位數四捨五入比對，也試 ×100，取絕對值 | `python -X utf8 reconcile_report.py report_export.txt` | 終端機：檢查數、對上比例、對不上清單（依章節） |
| `reconcile_annuity.py` | 年金化比例嚴格對帳：只看含「年金／alpha／全買」的行，只對 `*_fixalpha*` 輸出檔；對不上 fixalpha 但對得上舊檔的列為「疑似舊值」 | `python -X utf8 reconcile_annuity.py report_export.txt` | 終端機：對上、疑似舊值、完全對不上 |
| `reconcile_cells.py` | 表格逐列綁定：每列所有數值格（第一欄是情境標籤，不要求）須在同一輸出檔的 WIN 行內 | `python -X utf8 reconcile_cells.py report_export.md 12` | 終端機摘要 + `cell_binding.csv` |
| `reconcile_prose.py` | 正文逐句綁定：每句的數字是否在同一輸出檔的 WIN 行內 | `python -X utf8 reconcile_prose.py report_export.md 12` | 終端機摘要 + `prose_binding.csv` |
| `reconcile_common.py` | 共用：章節引用剝除、白名單讀取、數字索引 | 被其他腳本匯入 | — |
| `reconcile_allow.txt` | 白名單：外部校準輸入、推導值、章節編號 | 見下 | — |

## 結果怎麼讀

- `reconcile_cells.py` 的 CSV「狀態」欄：
  - `視窗內`：同一輸出檔 WIN 行內找到，附 `檔名:行號`。
  - `同檔他處`：同檔但在視窗外（一列的數字分在檔案不同區塊），附最近一行。
  - `未綁定`：最佳檔裡完全找不到。
- `reconcile_prose.py` 的分級：綁定（同檔視窗內全有）／同檔（同檔但視窗外）／跨檔（全找得到但分散在多個檔，常見於比較不同次跑的句子）／缺（有數字全輸出檔都沒有）。
- `reconcile_annuity.py` 的「疑似舊值」要人工看上下文：同一行出現「年金」字樣但講別的事（如房產變現、BLS 消費），或刻意保留修正前後對照（例如 27.7% 對 31.5%），都不是錯誤。
- `WIN` 預設 12 行（`reconcile_cells.py`、`reconcile_prose.py` 相同）。調大會讓綁定更寬鬆。

## 白名單 `reconcile_allow.txt`

每行 `數字  # 理由`。放不是本研究程式輸出的數字：外部統計輸入（如失能率 16.47%、平均餘命 80.77）、算式推導值（如 0.121），以及章節編號 3.13–3.19。
`reconcile_report.py`、`reconcile_cells.py`、`reconcile_prose.py` 都讀它。

注意：白名單按數字比對，不分位置。放進去的數字若在報告別處剛好也是結果值，就不會被檢查。不要放太普通的數字（例如 1.5）。

## 限制

- 只能確認「數字出現在輸出檔的某處／某個視窗」，不能保證語意正確（對的欄位、對的情境）。
- 新舊輸出檔並存時，舊檔裡的舊數字可能讓過期數字也對得上；年金相關章節用 `reconcile_annuity.py` 限制到 `*_fixalpha*`。`run_review_checks.txt` 雖然檔名沒有 fixalpha，但已用修正後的程式重跑，內容屬修正後。
- 同一數字在檔內出現多次時，取第一個符合的視窗，行號不保證是報告當初引用的那一行。
- 模型以 5 位小數的資料計算（如 22 年安全資產平均 0.00085），輸出檔可能印成 0.09%，報告寫 0.085%；四捨五入位數不同時比對看的是同位數捨入。

- 2026-11-30 長照年金公平價修正後，`ltc_cost_check`、`ltc_rerun`、`ltc_mort_sens`、`early_giving` 的新輸出在 `run_*_fixltcF.txt`（其餘長照年金化比例以它們為準，`*_fixalpha.txt` 同名檔屬修正前）。`reconcile_annuity.py` 只認 `*fixalpha*`，所以 0.81、21.52、20.20 這類新數字會被列為「疑似舊值」，屬誤報。

## 程式修正紀錄（對應報告 3.19）

2026-11-30 修了兩處，皆保留備份檔（`.bak2`／`.bak6`）：

| 修正 | 位置 | 內容 | 影響 |
| --- | --- | --- | --- |
| 長照年金公平價 | `die_with_zero_ltc.py` 新增 `annuity_factor_ltc`，`LTCPolicy` 改用它 | 價格因子 F 原本用健康者存活，65 歲同期群含失能者較高死亡率；改用同期群存活。22 年樣本 F 由 21.52 降為 20.20（原本高估 6.5%） | 長照章節年金化比例變高（gamma=2 官方自付 22 年 16%→26%、54 年 53%→71%）；「年金化隨失能者死亡危險倍數升高而下降」反轉為略升 |
| 遺產效用折現 | `die_with_zero_model.py` 的 `bq_u` 改為 `beta ** (death_age - p.start + 1)` | 原本少折一期 | 只影響 `early_giving.py` 的診斷量，福利增加只在第 4 位小數變動，不影響策略 |

已重跑：`ltc_cost_check`、`ltc_rerun`、`ltc_mort_sens`、`early_giving`、`test_ltc`，輸出在 `run_*_fixltcF.txt`。`gap_metric.py`、`ltc_age_check.py` 不買年金，不受影響，沒重跑。同名的 `*_fixalpha.txt` 長照檔屬修正前，不要再引用。

查證腳本 `check_code_issues.py`（輸出 `run_code_issues.txt`）另外量到：財富格點上限 80、年金給付上限 2.0、消費格 nC 60→180 都可忽略（V(w0) 變動約 0.03%）；不改程式。

## 建議流程

1. 匯出報告（text 與 markdown 各一份）。
2. `reconcile_report.py`：應為對不上 0。
3. `reconcile_annuity.py`：檢查年金化比例有沒有舊值。
4. `reconcile_cells.py`、`reconcile_prose.py`：看「未綁定」「缺」與「同檔他處」的清單。
5. 新增外部輸入時，補進 `reconcile_allow.txt` 並寫理由。

## 補測腳本（對應報告 3.20、3.21）

| 腳本 | 輸出 | 內容 |
| --- | --- | --- |
| `geo_block.py` | `run_geo_block.txt` | 股票報酬鎖幾何平均、區塊自助法（無醫療設定） |
| `merton_diag.py` | `run_merton_diag.txt` | Merton 股票比重差距：求解抽樣組數與格點數。第五組因記憶體不足失敗；「同一抽樣的最佳比重」欄全為 0.000，疑為診斷程式問題，未引用 |
| `annuity_stress.py` | `run_annuity_stress.txt` | 年金加價格（0%–80%）、折現率與死亡率改善的等價加價。其中 C 段「福利增加降到 0 的加價」內插邏輯不可靠（福利增加不會為負），報告只引用「年金化比例 <1% 的最小加價」 |

`sens_global_ce.py`（輸出 `run_sens_global_ce.txt`，對應報告 3.14 的「C1 重述」）：同 `sens_global.py` 的 150 組樣本，量剩零對 4% 法則、最佳固定規則、最佳攤提式的等價年消費差（CE，`baseline_check.py` 的算法）。原 C1「剩零福利 > 4% 法則」是模型內一致性，100% 成立不提供資訊。

`safety_net.py`（輸出 `run_safety_net.txt`，對應報告 3.22）：缺口進入效用（每年缺口 × kappa 的懲罰，kappa=0 為原模型），DP 重新求解，模擬福利一律扣同樣懲罰。用 `inspect.getsource` 在記憶體中修補 `solve` 與 `simulate`，沒有改核心模型檔。白名單新增章節編號 3.20–3.22。

可重現性（版本控制、一鍵重跑 `run_all.py`、章節→腳本→輸出對照表、套件版本）見 `REPRODUCE.md`。核心模型舊備份在 `archive/`。

報告摘要的「主要結果一覽」表每列同時引用多個輸出檔，逐列綁定會顯示「部分」（例如 2 列，各自的數字分散在 `run_sens_global`、`run_safety_net`、`run_annuity_stress` 等檔），屬設計上的跨檔摘要；全域對帳（`reconcile_report.py`）仍要求每個數字在某個輸出檔出現。

## 對帳工具的已知盲點（2026-12-01 突變測試）

故意把報告新章節的 5 個數字改錯一個位數：`reconcile_report.py` 抓到 3 個，漏掉 2 個。原因：(1) 改錯後的值剛好也出現在別的輸出檔（22.9%）；(2) 比對會試 ×100，`5.7%` 被 `+0.057` 誤綁（5.2%→5.7%）。所以「對不上 0」不等於數字都正確，只代表每個數字都在某個輸出檔出現；關鍵數字仍需對照原輸出檔人工核對，語意（對的欄位、對的情境）工具檢查不到。

> 對帳工具讀的是中文報告的匯出（`docs/report.zh-TW.md`，或從 Claude Docs 重新匯出的 `report_export.*`）；`docs/report.md` 是英文翻譯，不是對帳的對象。
