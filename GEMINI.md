# GEMINI.md — Heart Disease 2020: Association Rules 工作分解計畫

> 語言：繁體中文
> 目標：在 **Indicators of Heart Disease 2020** 資料集上，找出 **5 條具意義的關聯規則**，並提交 **.py 程式**與**報告（Word/PPT/PDF）**，清楚說明規則的產生流程、評估指標與選取理由（意義/重要性）。


## 任務 0｜需求確認與輸出物清單

* [ ] 明確需求：依.docs/notebook.md與作業說明，使用 2020 心臟病指標資料集，挖掘 **5 條高品質規則**（含意義解釋）
* [ ] 輸出物清單：

  * [ ] `heart_rules.py`（完整可執行、含隨機種子/版本資訊）
  * [ ] 報告（擇一）：`report.pptx` / `report.pdf` / `report.docx`
  * [ ] 附件：`rules.csv`（規則 + 指標）、`figures/`（圖表）
  * [ ] `README.md`（如何重現、依賴、步驟）

---

## 任務 1｜環境與資料取得

* [ ] 建立/確認 Python 環境（>=3.10）：`pandas`, `mlxtend`, `numpy`, `matplotlib`
* [ ] 載入資料：`/mnt/data/heart_2020_cleaned.csv`
* [ ] 參考課堂.docs/notebook.md概念與評估指標（support / confidence / lift / leverage / conviction 等）

---

## 任務 2｜資料理解（EDA）

* [ ] 欄位型態盤點：二元（Yes/No）、多類別（AgeCategory, Race 等）、連續（BMI, SleepTime）
* [ ] 缺失值/異常檢查（若無缺失仍需記錄結果）
* [ ] 目標欄位：`HeartDisease` 分佈（不平衡說明）
* [ ] 初步交叉列聯：與 `HeartDisease`、`Diabetic`、`Smoking`、`DiffWalking` 等的關係
* [ ] 產出 1–2 張圖（比例長條圖）供報告使用

---

## 任務 3｜交易化與前處理策略

> 關聯規則需要 **布林/分類**特徵。將資料轉為 **One-Hot**（或 Boolean）交易表。

* [ ] 二元欄位（Yes/No）→ 直接映射為 {欄位=Yes} 事件
* [ ] 多類別欄位（如 `AgeCategory`, `Race`）→ One-Hot：`AgeCategory=elderly` 等
* [ ] 連續欄位分箱：

  * [ ] `BMI` → 依分位或等寬：如 `BMI=High`, `BMI=Middle-High`, `BMI=Medium`, `BMI=Low`
  * [ ] `SleepTime` → 類似策略（可針對睡眠不足/過多額外建立二元旗標）
* [ ] 排除過度主觀或與規則意義較弱之欄（可在報告中交代刪除理由）
* [ ] 產出：**交易矩陣 DataFrame**（列：個體、欄：item，值：True/False）

---

## 任務 4｜頻繁項集與規則挖掘（Apriori / FP-Growth）

* [ ] 設定初始門檻：`min_support`（如 0.02~0.05 區間試探）、`min_confidence`（如 ≥0.3/0.4/0.5 比較）
* [ ] 使用 `mlxtend.frequent_patterns.apriori` 或 `fpgrowth` 產生頻繁項集
* [ ] 用 `association_rules` 產生規則（支援度、信賴度、lift、leverage、conviction 全部計算）
* [ ] **目標導向**：將 `HeartDisease=Yes` 儘量置於 **右側(RHS)**，利於解釋（同時也觀察 `HeartDisease=No` 的對比規則）
* [ ] 產出候選規則表 `rules_raw.csv`

---

## 任務 5｜規則品質評估與去冗餘

* [ ] 指標篩選：

  * [ ] 最低 **support**（避免稀有噪聲）
  * [ ] 最低 **confidence**（條件下的命中率）
  * [ ] **lift > 1**（正相關），優先 **lift** 高者（如 >1.5 作為強相關門檻候選）
  * [ ] **leverage** 與 **conviction** 提供次佐證（值越大越強）
* [ ] 去冗餘：若存在 {A,B}→Y 與 {A,B,C}→Y 且指標相近，保留較簡潔者或支持度更高者
* [ ] **Closed / Maximal** 思維：偏好不被超集合支撐覆蓋的規則（文字說明即可）
* [ ] 產出精簡表 `rules_pruned.csv`

---

## 任務 6｜挑選最終 5 條規則與詮釋

* [ ] 依**可行動/可解釋性**挑選（對健康介入、風險溝通有啟發）
* [ ] 每條規則需包含：

  * [ ] 規則本體（X → Y）
  * [ ] 指標：support、confidence、lift、leverage、conviction
  * [ ] 解釋：為何有意義（流行病學/常識/資料現象）
  * [ ] 注意事項：可能混雜因子、偏誤（selection bias、proxy 變數）
* [ ] 產出 `top5_rules.csv` + 摘要圖（條件機率/馬賽克圖或條形比較圖）

---

## 任務 7｜可重現程式與實驗日誌

* [ ] 撰寫 `heart_rules.py`：

  * [ ] 讀檔、前處理（含分箱、One-Hot）
  * [ ] 挖掘（多組門檻可引數化）
  * [ ] 輸出：`rules_raw.csv`, `rules_pruned.csv`, `top5_rules.csv`
  * [ ] 圖表輸出到 `figures/`
  * [ ] `--seed`、`--min_support`、`--min_conf` 命令列參數
* [ ] 在 README 記錄套件版本與執行指令

---

## 任務 8｜報告撰寫（Word/PPT/PDF 擇一）

* [ ] **背景與資料**：資料來源、欄位、樣本量、限制
* [ ] **方法**：交易化、門檻設定、演算法（Apriori/FP-Growth）
* [ ] **結果**：Top 5 規則表與指標、可視化
* [ ] **討論**：規則意義、可能偏誤、與文獻/常識是否一致、可行建議
* [ ] **結論**：重點回顧與未來工作（例如分層分析、不同門檻敏感度）

---

## 任務 9｜品質保證（QA）

* [ ] 檢查 5 規則是否互有重複/冗餘
* [ ] 檢查 lift 是否皆 > 1（或明確說明例外合理性）
* [ ] 檢查支援度不至過低（避免 overfit 或隨機巧合）
* [ ] 檢查 `.py` 可在乾淨環境一次跑完，產出所有檔案
* [ ] 檢查報告圖表字級與可讀性

---

## 任務 10｜提交包裝

* [ ] 最終檔案結構：

```
.
├── heart_rules.py
├── README.md
├── data/
│   └── heart_2020_cleaned.csv
├── outputs/
│   ├── rules_raw.csv
│   ├── rules_pruned.csv
│   ├── top5_rules.csv
│   └── figures/
│       ├── support_lift_scatter.png
│       └── rule_barplots.png
└── report.pptx  （或 report.pdf / report.docx）
```

* [ ] 壓縮與命名規範（學號_姓名_AssociationRules.zip）

---

## 參考門檻與小抄

* [ ] `min_support`：先以 0.02~0.05 範圍網格搜尋，觀察規則數量與品質
* [ ] `min_confidence`：0.3、0.4、0.5 三檔比較
* [ ] `lift`：> 1（正相關），> 1.5 視為更強；視情況記錄平均/中位數
* [ ] 規則 RHS 優先：`HeartDisease=Yes`（輔以 `HeartDisease=No` 作對照）

---

## 規則候選靈感（僅作為探索引導，最終以實驗為準）

* [ ] `{Diabetic=Yes, DiffWalking=Yes} → {HeartDisease=Yes}`
* [ ] `{AgeCategory=elderly, PhysicalActivity=No} → {HeartDisease=Yes}`
* [ ] `{Smoking=Yes, BMI=High} → {HeartDisease=Yes}`
* [ ] `{SleepTime=Low, PhysicalActivity=No} → {HeartDisease=Yes}`
* [ ] `{KidneyDisease=Yes} → {HeartDisease=Yes}`（單體但 lift 可能高）

---

## 報告頁面骨架（PPT 範例）

* [ ] 封面：題目、姓名/學號、日期
* [ ] 背景與資料（1–2 頁）
* [ ] 方法（1–2 頁）：前處理、Apriori/FP-Growth、門檻
* [ ] 結果（2–3 頁）：Top 5 規則表與圖
* [ ] 討論（1–2 頁）：意義、限制、偏誤
* [ ] 結論（1 頁）：重點與延伸

---

## 風險控管與備案

* [ ] 若規則過少：降低 `min_support`、改用 FP-Growth、調整分箱/合併稀有類別
* [ ] 若規則過多：提高 `min_support` / `min_confidence`，並加上去冗餘邏輯
* [ ] 若 `HeartDisease=Yes` 規則過弱：改採分層（例如僅在 40+ 或 elderly 子群挖掘）

---

## 驗收標準（對齊評分）

* [ ] **完整性**：流程清楚、可重現（.py + README）
* [ ] **品質**：5 條規則具備高 lift/conviction，且有醫療/行為意義
* [ ] **表達**：報告結構、圖表清晰、每條規則皆有解釋與限制說明
* [ ] **對齊課件**：名詞與方法與課堂.docs/notebook.md一致，適度引用其定義與指標解釋
