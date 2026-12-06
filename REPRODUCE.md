# 可重現性說明

教育與研究用途，不構成投資建議。

## 環境

- Python 3.13.5（Windows 11），套件版本見 `requirements.txt`（numpy 2.2.6、scipy 1.17.1、pandas 2.3.3、matplotlib 3.10.0）。
- 模擬使用固定隨機種子；同一程式、同一套件版本下，重跑應得到逐行相同的輸出（見下方「乾淨環境完整重跑結果」）。換套件版本可能造成末位數差異。
- 多進程腳本（`sens_global.py`、`safety_net.py` 等）會吃滿 CPU；`merton_diag.py` 原第 5 組設定 `(101, 20000, 320, 400)` 需約 19 GiB，已自腳本移除（腳本內有註解），現為 4 組。

## 一鍵重跑

```powershell
python -X utf8 run_all.py --list                      # 登記表
python -X utf8 run_all.py --chapter 3.20             # 只跑某一章相關腳本
python -X utf8 run_all.py --only geo_block,safety_net
python -X utf8 run_all.py --all --compare            # 全部重跑並與現行輸出逐行比對（數小時）
```

輸出寫到 `rerun_out/`，不會覆蓋專案裡既有的 `run_*.txt`。核心模型檔（`die_with_zero_model.py`、`die_with_zero_annuity.py`、`die_with_zero_ltc.py`）的舊版備份已移到 `archive/`，版本歷史改由 git 記錄。

## 章節 → 腳本 → 現行引用的輸出檔

章節欄依報告內文引用與腳本主題推定，未逐一核對；輸出檔以「修正後的最新版」為準（`*_fixltcF` ＞ `*_fixalpha` ＞ 無後綴；同名的舊後綴檔屬修正前，不要引用）。標「依檔名推定」的 4 個輸出檔（`book_claims_test`、`labor_supply`、`diag_med_ushape`、`housing_test`）已於 2026-12-01 用輸出格式與修改時間核對，對應成立。

| 腳本 | 報告章節 | 現行引用的輸出檔 | 備註 |
| --- | --- | --- | --- |
| `build_long_returns.py` | 2.3 | `run_build_long_returns_output.txt` |  |
| `book_data_check.py` | 3.1 | `run_book_data_check_output.txt` |  |
| `med_survey.py` | 3.1 | `run_med_survey_fixalpha.txt` |  |
| `memory_dividend.py` | 3.2 | `run_memory_dividend_output.txt` |  |
| `test_gamma_health.py` | 3.3 | `run_test_gamma_health_fixalpha.txt` | 抽樣求解（`exact_hist=False`、`solve_seed=0`）單種子，僅供參考；報告 3.3 的表（3 種種子）實際取自 `multiseed.py` 的 `run_multiseed_exact_fixalpha.txt`（`exact_hist=True`）。差異來源已釐清：求解抽樣雜訊，抽樣版年金化比例比精確版低約 6–15 個百分點（例：gamma=2、下限 0.3 為 22% 對 31%） |
| `test_annuity_load.py` | 3.4 | `run_test_annuity_load_fixalpha.txt` | 報告 3.4 的表實際取自 `verify_summary.py`（`run_verify_summary_fixalpha.txt`）與 `annuity_stress.py`；此檔為抽樣求解（`exact_hist=False`、`solve_seed=0`）單種子，數字不同。差異來源已釐清（2026-12-01 實測）：求解抽樣雜訊，不是錯誤；`solve_seed=1` 的 gamma=2 加價 0% 為 49%（`solve_seed=0` 為 22%），`exact_hist=True` 則與 `verify_summary` 一致（31%／12%／2%）。報告不要引用此檔 |
| `early_giving.py` | 3.5 | `run_early_giving_fixltcF.txt` |  |
| `time_buckets.py` | 3.6 | `run_time_buckets_output.txt` |  |
| `peak_test.py` | 3.6 | `run_peak_test_output.txt` |  |
| `book_claims_test.py` | 3.6 | `run_book_claims_output.txt` | 輸出檔對應已核對 |
| `labor_supply.py` | 3.6 | `run_labor_output.txt` | 輸出檔對應已核對 |
| `med_rerun.py` | 3.7 | `run_med_rerun_fixalpha.txt` |  |
| `med_long.py` | 3.7 | `run_med_long_fixalpha.txt` |  |
| `ltc_cost_check.py` | 3.8,3.18,3.19 | `run_ltc_cost_check_fixltcF.txt` |  |
| `ltc_rerun.py` | 3.8,3.19 | `run_ltc_rerun_fixltcF.txt` |  |
| `test_ltc.py` | 3.8 | `run_test_ltc_fixltcF.txt` |  |
| `ltc_mort_sens.py` | 3.9,3.19 | `run_ltc_mort_sens_fixltcF.txt` |  |
| `diag_ushape.py` | 3.10 | `run_diag_ushape_output.txt` |  |
| `diag_cmin.py` | 3.10 | `run_diag_cmin_output.txt` |  |
| `diag_med_ushape.py` | 3.10 | `run_med_ushape_output.txt` | 輸出檔對應已核對 |
| `convergence.py` | 3.11 | `run_convergence_output.txt` |  |
| `long_sample.py` | 3.12 | `run_long_sample_fixalpha.txt` |  |
| `num_validation.py` | 3.13 | `run_num_validation_output.txt` |  |
| `num_validation_D.py` | 3.13 | `run_num_validation_D_output.txt` |  |
| `sens_global.py` | 3.14 | `run_sens_global_fixalpha.txt` |  |
| `sens_global_ce.py` | 3.14 | `run_sens_global_ce.txt` |  |
| `gap_metric.py` | 3.15 | `run_gap_metric_output.txt` |  |
| `plot_consumption_path.py` | docs | `run_consumption_path.txt` | 產生 `docs/consumption_path.png`（最佳消費路徑圖） |
| `plot_lifecycle.py` | docs | `run_lifecycle_stages.txt` | 產生 `docs/lifecycle_stages.png`（資產、消費、年投資的生命週期階段圖） |
| `plot_nominal_pension.py` | docs | `run_nominal_pension.txt` | 產生 `docs/nominal_pension.png`（年金完全抗通膨 vs 名目年金通膨 2% 的對照） |
| `plot_tax_scenarios.py` | docs | `run_tax_scenarios.txt` | 產生 `docs/tax_scenarios.png`（稅前 vs 薪資稅 vs 薪資稅＋投資獲利稅；稅率為示意假設） |
| `low_noise_rerun.py` | docs | `run_low_noise_rerun.txt` | 名目年金與稅務情境的低雜訊配對重跑（`nS=500`、5 組種子；差距為配對差距±標準誤） |
| `jst_returns.py` | 3.16 | `run_jst_returns_fixalpha.txt` |  |
| `ltc_age_check.py` | 3.16 | `run_ltc_age_check_output.txt` |  |
| `housing_test.py` | 3.17 | `run_housing_output.txt` | 輸出檔對應已核對 |
| `baseline_check.py` | 3.19 | `run_baseline_check_output.txt` |  |
| `review_checks.py` | 3.19 | `run_review_checks.txt` |  |
| `check_code_issues.py` | 3.19 | `run_code_issues.txt` |  |
| `geo_block.py` | 3.20 | `run_geo_block.txt` |  |
| `merton_diag.py` | 3.20 | `run_merton_diag.txt` | 第 5 組設定已移除（需約 19 GiB）；輸出為 4 組設定 |
| `merton_same_sample.py` | 3.20 | `run_merton_same_sample.txt` | 補算 merton_diag 的「同一抽樣最佳比重」欄（原欄有符號錯誤） |
| `annuity_stress.py` | 3.21 | `run_annuity_stress.txt` |  |
| `safety_net.py` | 3.22 | `run_safety_net.txt` |  |
| `multiseed.py` | 3.1,3.11 | `run_multiseed_exact_fixalpha.txt` | manual:輸出依腳本內 NS、EXACT 常數而異，需手動切換 |
| `sens_global_seed.py` | 3.14,3.19 | `run_sens_global_seed101_fixalpha.txt` | manual:種子在腳本內 SEED 常數，需手動改 |
| `tw_age_table.py` | 2.2 | `run_tw_age_table_output.txt` | manual:需要外部原始檔作為參數 |
| `ntd_profile.py` | 新台幣版 | `data/tw_ntd_profile.csv`、`dashboard/data.js` | 見 `docs/ntd_dashboard.md` |
| `ntd_calibrate.py` | 新台幣版 | `run_ntd_calibrate.txt`、`data/ntd_calibration.csv` | 約 5 分鐘（多進程）；前兩輪輸出為 `run_ntd_calibrate_round1/2.txt` |
| `ntd_scenarios.py` | 新台幣版 | `run_ntd_scenarios.txt`、`data/ntd_scenarios.csv` | 約 5 分鐘（多進程） |
| `build_dashboard.py` | 新台幣版 | `dashboard/dwz_dashboard.html` | 把儀表板打包成單檔 |
| `ntd_identify.py` | 新台幣版 | `run_ntd_identify.txt`、`data/ntd_identify.csv`、`dashboard/defaults.js` | 約 6 分鐘（多進程）；寫入近似最佳參數組 |
| `ntd_convergence.py` | 新台幣版 | `run_ntd_convergence.txt` | 約 5 分鐘（多進程） |
| `ntd_golden.py` | 新台幣版 | `run_ntd_golden.txt`、`dashboard/golden.js` | 約 5 分鐘；之後在瀏覽器開 `dashboard/test.html` 跑 JS 引擎回歸測試 |

## 乾淨環境完整重跑結果（2026-12-02）

全新 clone、新 venv（requirements.txt 版本），`run_all.py --all --compare` 共 38 個登記腳本（3 個 manual 除外）：

- 逐行相同：其餘腳本（含 `geo_block`、`annuity_stress`、`safety_net`、`sens_global_ce`、`gap_metric`、`baseline_check` 等）。
- 僅行序（多進程）或計時不同、排序後內容相同：`med_rerun`、`jst_returns`、`test_ltc`。
- 內容不同：`convergence` 的 C 組（年金化比例）行。舊輸出檔為年金折現率修正前所跑，已以重跑結果取代；報告 3.11 引用的耗盡率與福利差（A、B 組）未變，年金化比例取自 `multiseed` 的 `run_multiseed_nS1500_fixalpha.txt`。
- `merton_diag`：現行 4 組設定的輸出已重產並取代舊檔（舊檔含第 5 組失敗訊息與本機路徑）。`num_validation` 輸出同樣已更新。其牆鐘時間（約 35000 秒）不可靠，不代表實際計算量。
- 需 `data/twse_taiex_tr_monthly.csv`（不隨 repo 散布）的 10 個腳本：`build_long_returns`、`test_gamma_health`、`test_annuity_load`、`book_claims_test`、`med_rerun`、`test_ltc`、`diag_ushape`、`diag_cmin`、`diag_med_ushape`、`convergence`。補上 CSV 後全部可重跑，結果如上。

## 無法一鍵重現的項目

- `multiseed.py`：輸出隨腳本內常數 `NS`、`EXACT` 而異（`run_multiseed_exact_*`、`run_multiseed_nS500_*`、`run_multiseed_nS1500_*` 是不同設定），需手動改常數後重跑。
- `sens_global_seed.py`：種子寫在腳本內 `SEED`（101、102 各一個輸出），需手動改。
- `tw_age_table.py`、`build_twse_csv.py`：需要外部原始檔當命令列參數（來源見 `data/SOURCES.md`）。
- 歷史輸出檔中部分是用較舊版程式跑的（`*_output.txt`，年金折現率與年金化比例平均修正前）：受影響者都已有 `*_fixalpha`／`*_fixltcF` 重跑版，對帳工具（`docs/reconcile.md`）只認新版。

## 版本控制

專案已用 git 管理。修改核心模型前請先提交；報告數字由人工轉寫，轉寫後用 `reconcile_*.py` 對帳（見 `docs/reconcile.md`）。
