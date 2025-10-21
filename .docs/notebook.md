# 關聯規則探勘筆記

## 關聯規則基本概念

### 定義
關聯規則（Association Rule）是描述資料中項目共同出現關係的「如果-那麼」規則，形式為 $X \rightarrow Y$，其中 $X$ 和 $Y$ 是不相交的項目集。

- **意義**：這種關係代表項目共同發生的模式，**但不代表因果關係**。關聯規則發現的是**相關性**而非因果。

### 應用場景
最經典的應用是**市場購物籃分析（Market Basket Analysis）**，用於：
- 優化商品擺放
- 交叉銷售策略
- 商品推銷與推薦
- 庫存管理

**經典範例**：著名的「尿布與啤酒」規則，表示顧客購買尿布時也常順帶購買啤酒。

### 關聯 ≠ 因果
再次強調，關聯規則揭示的是項目在資料中的**同現關係**，並不代表一種項目出現會導致另一種出現。
- **範例**：`{Diaper} \rightarrow {Beer}` 只是相關，可能的解釋是帶小孩的成年男性傍晚買尿布時順便買啤酒，而非尿布“造成”啤酒的銷售。

### 範例規則
從一組交易 `{Milk, Diaper, Beer}` 中，可以導出多條規則：
- `{Milk, Diaper} \rightarrow {Beer}` (support = 0.4, confidence = 0.67)
- `{Milk, Beer} \rightarrow {Diaper}` (support = 0.4, confidence = 1.0)
- `{Diaper, Beer} \rightarrow {Milk}` (support = 0.4, confidence = 0.67)
- `{Beer} \rightarrow {Milk, Diaper}` (support = 0.4, confidence = 0.67)

> **注意**：同一組項目集拆分出的不同規則，支持度相同但信賴度可能不同。

---

## 評估指標

評估關聯規則有多種客觀衡量指標，常用指標如下：

- **Support (支援度)**
  - **定義**：$P(X \cup Y)$，表示某項集在資料集中出現的頻率。
  - **意義**：衡量規則的適用廣度。高支援度表示規則不太可能是偶然巧合。通常會設定 `min_support` 門檻。

- **Confidence (信賴度)**
  - **定義**：$P(Y \mid X) = \frac{support(X \cup Y)}{support(X)}$，表示在包含 $X$ 的交易中同時也包含 $Y$ 的比例。
  - **意義**：衡量規則的可靠性。高信賴度表示 $X$ 發生時 $Y$ 也發生的機率大。常會設定 `min_confidence` 門檻。

- **Lift (提升度)**
  - **定義**：$\mathrm{lift}(X \rightarrow Y) = \frac{P(X \cup Y)}{P(X)\times P(Y)}$，衡量規則的關聯強度。
  - **意義**：
    - `lift = 1`：$X$ 與 $Y$ 獨立無關。
    - `lift > 1`：$X$ 與 $Y$ 有正向關聯。
    - `lift < 1`：$X$ 與 $Y$ 呈負相關。
  - 提升度突顯規則的**意外程度**，值越大代表關聯越強。

- **Leverage (槓桿率)**
  - **定義**：$\text{leverage}(X,Y) = P(X \cup Y) - P(X)P(Y)$。
  - **意義**：衡量實際共同出現頻率與獨立假設下預期頻率的**差值**。值越大，代表偏離獨立的程度越高。

- **Conviction (確信度)**
  - **定義**：$\text{conviction}(X \rightarrow Y) = \frac{1 - P(Y)}{1 - conf(X \rightarrow Y)}$。
  - **意義**：度量規則的「不可違逆性」。值越大表示規則越可靠。若信賴度為 1，則確信度為 $\infty$。

> **綜合考量**：篩選規則時常同時考量多個指標。例如，高信賴度但支援度極低的規則可能是噪訊。提升度則用於排除因後件本身常見而導致信賴度高的“平凡”規則。

---

## 關聯規則演算法

### Apriori 演算法

- **原理 (Apriori Principle)**：利用向下封閉性（anti-monotonicity）進行剪枝。
  - **核心**：若一個項集是頻繁的，則其所有子集也必是頻繁的。反之，若一個項集不頻繁，則其所有超集也必不頻繁。

- **步驟**：
  1. **找出頻繁 1-項集** ($F_1$)：掃描資料庫，計算各單項的支持度。
  2. **產生候選 k-項集** ($C_k$)：由頻繁 (k-1)-項集自我連接產生，並剪除含有不頻繁子集的候選。
  3. **計算支持度**：再次掃描資料庫，計算 $C_k$ 中各候選項的支持度。
  4. **產生頻繁 k-項集** ($F_k$)：保留支持度達標的候選。
  5. **重複 2-4** 直到無法再產生新的頻繁項集。
  6. **生成規則**：從頻繁項集中抽取高信賴度的規則。

- **優缺點**：
  - **優點**：概念簡單，易於實現，能找到所有滿足條件的規則。
  - **缺點**：當資料集大或 `minsup` 低時，會產生大量候選項集，計算成本高，I/O 開銷大。

### FP-Growth 演算法

- **核心思想**：採用「模式增長」策略，透過構建一棵**頻繁模式樹 (FP-tree)** 來壓縮資料，避免產生候選項集。

- **步驟**：
  1. **建立 FP-tree**：
     - **第一次掃描**：計算單項支持度，篩選並排序頻繁項。
     - **第二次掃描**：將每筆交易的頻繁項按序插入 FP-tree。
  2. **遞迴挖掘**：
     - 對每個頻繁項，收集其**條件模式基底 (conditional pattern base)**。
     - 基於條件基底構建**條件 FP-tree**，並在小樹上遞迴挖掘。

- **優缺點**：
  - **優點**：不產生候選，計算量顯著減少。通常比 Apriori 快，只需兩次資料庫掃描。
  - **缺點**：實作較複雜，若資料沒有太多共用前綴，FP-tree 可能會很大。

### ECLAT 演算法

- **核心概念**：採用**垂直資料格式**，為每個項目保存一份 **TID-list**（交易 ID 列表）。

- **步驟**：
  - 利用 TID-list 的**交集運算**來快速計算項集的支持度。
  - 遞迴地交叉運算 TID-list 來獲取頻繁項集。

- **優缺點**：
  - **優點**：支持度統計快，省去多次掃描資料庫的成本。
  - **缺點**：可能產生大量中間 TID-list，佔用大量記憶體，尤其在密集資料集上。

---

## 多重最小支持度 (Multiple Minimum Support)

- **動機**：在實際應用中，不同項目的出現頻率差異很大。單一 `minsup` 門檻可能過濾掉罕見但重要的模式，或產生過多不重要的模式。
- **做法**：為不同項目指定不同的最低支持度要求 $MS(i)$。對於項集 $X$，其門檻為 $MS(X) = \min\{MS(i) : i \in X\}$。
- **挑戰**：支持度的**反單調性不再成立**，這使得子集不頻繁但超集頻繁的情況可能發生，違背了 Apriori 原則。
- **解決方案**：需要調整 Apriori 演算法的候選產生和剪枝策略（如 MS-Apriori）。

---

## Python 實作範例 (`mlxtend`)

### 1. 資料準備與編碼
使用 `TransactionEncoder` 將交易列表轉換為 one-hot 編碼的布林矩陣。

```python
from mlxtend.preprocessing import TransactionEncoder
import pandas as pd

dataset = [
    ['Milk', 'Diaper', 'Beer'],
    ['Milk', 'Bread', 'Diaper', 'Beer', 'Eggs'],
    ['Milk', 'Bread', 'Eggs'],
    ['Bread', 'Diaper', 'Eggs'],
]

te = TransactionEncoder()
te_ary = te.fit(dataset).transform(dataset)
df = pd.DataFrame(te_ary, columns=te.columns_)
# df 的值為 True/False 或 1/0
```

### 2. 挖掘頻繁項集
使用 `apriori` 或 `fpgrowth` 函數。

```python
from mlxtend.frequent_patterns import apriori, fpgrowth

# 使用 Apriori
freq_itemsets = apriori(df, min_support=0.5, use_colnames=True)

# 或使用 FP-Growth
# freq_itemsets = fpgrowth(df, min_support=0.5, use_colnames=True)

print(freq_itemsets)
```

### 3. 產生關聯規則
使用 `association_rules` 函數從頻繁項集中提取規則。

```python
from mlxtend.frequent_patterns import association_rules

rules = association_rules(freq_itemsets, metric="confidence", min_threshold=0.7)
rules = rules.sort_values('confidence', ascending=False)
print(rules[['antecedents','consequents','support','confidence','lift']])
```
- **常用參數**：
  - `metric`：可選 "confidence", "lift", "support", "leverage", "conviction"。
  - `min_threshold`：指定 `metric` 的最小門檻。
  - `use_colnames`：在結果中顯示項目名稱。

---

## `heart_2020_cleaned.csv` 作業說明

### 資料背景
- **來源**：美國 CDC 2020 年行為風險因子監測（BRFSS）調查。
- **樣本**：約 40 萬筆樣本，18 個特徵欄位。
- **欄位**：包含 `HeartDisease`、`BMI`、`Smoking`、`Diabetic`、`PhysicalActivity`、`AgeCategory` 等健康指標。

### 資料預處理策略
1.  **刪除主觀欄位**：如 `GenHealth`、`PhysicalHealth`、`MentalHealth`。
2.  **二元欄位轉換**：「Yes」轉為 1，「No」轉為 0。
3.  **簡化類別欄位**：
    - `Diabetic`：簡化為二分類（是/否）。
    - `AgeCategory`：歸為三類：`youth` (18-39), `middle-age` (40-64), `elderly` (65+)。
4.  **數值欄位離散化**：
    - `BMI` 和 `SleepTime`：使用等寬法切成 4 個區間。

### 探勘目標
- 找出與 `HeartDisease=Yes` 相關的**高信賴度**關聯規則。
- 挖掘心臟病的重要關聯因素組合。

### 參數選擇
- `min_support`：由於心臟病發生率不高（約 8.6%），建議設得相對較低（如 0.05），以確保 `HeartDisease=Yes` 本身是頻繁項。
- `min_confidence`：可設較高值（如 0.6 或 0.7），以篩選可靠規則。

### 規則評估
- **優先級**：優先檢視**信賴度高**且**提升度遠大於 1** 的規則。
- **支持度**：確保規則涉及的人群規模足夠大，避免過度擬合或隨機巧合。
- **目標**：找出兼具高信賴度、適當支持度與高提升度的有意義規則。