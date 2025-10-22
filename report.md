# Heart Disease Association Rules — Report

## 任務與目標
找出 Indicators of Heart Disease 2020 資料集中與 `HeartDisease`（心臟疾病）相關的 5 條代表性關聯規則，並說明篩選與意義。

截至：2025-10-23

## 使用方法與流程（簡要）
- 資料：使用已前處理的 `.datasets/preprocessed_heart_data.csv`（one-hot / binary 格式）。
- 演算法：使用 FP-Growth（mlxtend.frequent_patterns.fpgrowth）尋找頻繁項集，再以 mlxtend.frequent_patterns.association_rules 產生規則。
- 參數：初始 `min_support=0.05`, `min_confidence=0.3`。若未找到足夠多以 `HeartDisease` 為結果的規則，啟用 `--auto_tune`，會自動逐步降低 `min_confidence`（0.25, 0.2, 0.15, 0.1）直到找到至少 5 條或嘗試完所有門檻。

執行指令範例：

```bash
source .venv/bin/activate
python mine_rules.py --auto_tune
```

## 取得的 5 條代表性規則（在 auto_tune 下 min_confidence=0.1）
以下表格來自 `.datasets/hd_rules_debug.csv`，包含常用指標：support, confidence, lift 等。

| # | Antecedents | Consequents | antecedent support | consequent support | support | confidence | lift |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | {AgeCategory=Elderly} | {HeartDisease, Race=White} | 0.414772 | 0.070379 | 0.051596 | 0.124395 | 1.767490 |
| 2 | {AgeCategory=Elderly, Race=White} | {HeartDisease} | 0.345546 | 0.085595 | 0.051596 | 0.149316 | 1.744437 |
| 3 | {AgeCategory=Elderly} | {HeartDisease} | 0.414772 | 0.085595 | 0.060007 | 0.144675 | 1.690220 |
| 4 | {Smoking} | {HeartDisease} | 0.412477 | 0.085595 | 0.050148 | 0.121577 | 1.420369 |
| 5 | {Sex=Male} | {HeartDisease} | 0.475273 | 0.085595 | 0.050467 | 0.106185 | 1.240540 |

數值說明：
- support： antecedent 與 consequent 同時出現於資料的比例。
- confidence：在 antecedent 發生時，consequent 發生的機率（P(consequent | antecedent)）。
- lift：confidence / P(consequent)，>1 表示正相關（antecedent 的出現提升了 consequent 的發生率）。

## 選擇這些規則的理由
1. 直接相關性：三條規則直接指向 `HeartDisease` 作為唯一結果（規則 2、3、4、5；第1條為 multi-item consequent，但仍顯示年長者與白人族群與心臟病有顯著聯結）。
2. 可解釋性：Antecedents（年長、吸菸、男性、種族）都是臨床上常見的心血管風險因子或人口統計學特徵，容易用文字解釋。這使規則更有說服力。
3. 指標支撐：雖然 confidence 並非非常高（最低約 0.106），但 lift 均 >1（表示正相關），且 support 在可觀範圍（約 5%~6%），對於流行病學資料而言具有參考價值。

## 是否符合作業要求
- 要求：找到 5 條關聯規則並提交 `.py` 與報告文件。
- 我已在此專案中：
  - 更新並包含可直接執行的 `mine_rules.py`（已加入 `--auto_tune`）
  - 建立虛擬環境 `.venv` 並安裝需求套件（mlxtend, pandas 等）
  - 產出 `.datasets/hd_rules_debug.csv` 與 `.datasets/top5_rules.csv`
  - 撰寫此 `report.md`

因此目前狀態：符合要求（已找到並列出 5 條規則，並提交腳本與報告草稿）。建議你把 `report.md` 轉為 Word / PPT 或 PDF 再提交以符合作業格式需求。

## 附加建議
- 若要更保守的選擇規則（提高信賴度），可考慮手動調整 `min_confidence` 至 0.2 或 0.25 並視情況減少期望的規則數量。
- 我也可以替你把 `report.md` 轉成 PPT（簡短 5 張投影片）或生成一個 PDF（需你指定要 PPT 或 PDF）。

---
報告檔案已建立於專案根目錄：`report.md`。

