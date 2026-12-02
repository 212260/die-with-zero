# 貢獻指南

English summary at the end.

這是一個研究與教學專案，歡迎指出錯誤、補充驗證或改善文件。**本專案不構成投資、保險或退休規劃建議**，請勿以此名義提交內容。

## 最有價值的貢獻

1. **指出模型或數字的錯誤**：公式、單位、校準來源、報告與輸出檔對不上等。
2. **重現性回報**：你重跑某個腳本，結果與 repo 內的輸出檔不同。請附上 Python 與套件版本、作業系統、指令與差異。
3. **替代假設的檢驗**：例如不同的效用函數、死亡率來源、稅制，並說明與現行結果的差別。
4. **文件與翻譯**：README、REPRODUCE.md、資料來源說明。

## 開 Issue 前

- 先讀 [README.md](README.md) 的「已知限制」與 [REPRODUCE.md](REPRODUCE.md)，許多限制（債券只算票息、單一理性家戶、醫療自付分布為假設等）是已知的，不算新發現。
- 回報錯誤時請寫清楚：哪個檔案、哪一行或哪個輸出、你預期的結果、實際結果。
- 報告原件不在 repo 內；[docs/report.zh-TW.md](docs/report.zh-TW.md) 是中文匯出快照，[docs/report.md](docs/report.md) 是英文翻譯。報告內容的意見也請開 Issue，並註明章節編號。

## 提交 Pull Request

- 先開 Issue 討論，尤其是會改變模型結果的修改。
- 一個 PR 做一件事。修改核心模型檔（`die_with_zero_model.py`、`die_with_zero_annuity.py`、`die_with_zero_ltc.py`）前，請說明為什麼，以及哪些輸出會改變。
- **重現性規則**：
  - 隨機模擬要固定種子；同一程式、同一套件版本下，重跑應逐行相同。
  - 套件版本以 [requirements.txt](requirements.txt) 為準。要升級版本，請另開 PR 並說明輸出差異。
  - 新增實驗腳本時，請登記到 `run_all.py`，並在 [REPRODUCE.md](REPRODUCE.md) 的對照表加一列。
- **輸出檔**：
  - 修改了腳本的結果，請用 `python -X utf8 run_all.py --only <腳本名> --compare` 重跑，並更新對應的 `run_*.txt`。
  - 同名多版本以 `*_fixltcF` ＞ `*_fixalpha` ＞ 無後綴為準，不要引用舊後綴檔。
  - 輸出檔裡不要留下本機絕對路徑。
- **報告數字**：本專案報告由人工轉寫數字，之後用 `reconcile_*.py` 對帳（見 [docs/reconcile.md](docs/reconcile.md)）。若你的修改影響報告引用的數字，請在 PR 說明受影響的章節。
- 多進程腳本的輸出行序不固定，比對時以排序後內容為準。

## 資料與授權

- 程式碼與原創文字以 [MIT](LICENSE) 授權；提交 PR 即表示你同意以相同授權釋出你的貢獻。
- `data/` 內的資料各有自己的條款，見 [data/SOURCES.md](data/SOURCES.md)。
- **請不要提交**臺灣證券交易所報酬指數（`data/twse_taiex_tr_monthly.csv`）或其他未確認可再散布的資料。新增資料來源時，請在 `data/SOURCES.md` 寫明出處、取得日與授權條件。
- JST 資料為 CC BY-NC-SA 4.0（限非商業用途）。

## 行為準則

請保持理性、尊重與就事論事。對方法與數字的批評歡迎，人身攻擊不歡迎。

---

## English summary

This is a research and teaching project, not financial advice. Useful contributions: error reports, reproducibility reports (include Python/package versions, OS, command and diff), alternative-assumption checks, and documentation fixes.

- Open an issue first, especially for changes that alter model results. Read the "Known limitations" in [README.en.md](README.en.md) and [REPRODUCE.md](REPRODUCE.md) before reporting.
- Keep random seeds fixed; reruns under the pinned package versions in `requirements.txt` should be line-identical. Register new scripts in `run_all.py` and in the table in `REPRODUCE.md`.
- If a change alters a script's results, rerun it with `--only <name> --compare` and update the matching `run_*.txt`; no local absolute paths in outputs. Output precedence: `*_fixltcF` > `*_fixalpha` > no suffix.
- Report numbers are transcribed by hand and checked with `reconcile_*.py`; say which chapters your change affects.
- Contributions are released under MIT. Do not submit the TWSE index data or any data whose redistribution terms are unverified; document new sources in `data/SOURCES.md`. JST data is CC BY-NC-SA 4.0.
