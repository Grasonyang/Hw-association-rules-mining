import pandas as pd
from mlxtend.frequent_patterns import fpgrowth, association_rules
import os
import argparse

def mine_association_rules(min_support, min_confidence):
    """
    從前處理過的心臟病資料集中挖掘關聯規則。
    """
    # --- 路徑定義 ---
    input_path = os.path.join('.datasets', 'preprocessed_heart_data.csv')
    output_raw_path = os.path.join('.datasets', 'rules_raw.csv')
    output_pruned_path = os.path.join('.datasets', 'rules_pruned.csv')
    output_top5_path = os.path.join('.datasets', 'top5_rules.csv')

    # --- 資料讀取 ---
    df = pd.read_csv(input_path)

    # --- 關聯規則挖掘 ---
    # 步驟 1: 使用 FP-Growth 演算法找出頻繁項集 (Frequent Itemsets)
    # FP-Growth 比 Apriori 更快，特別是在特徵 (items) 數量多時
    frequent_itemsets = fpgrowth(df, min_support=min_support, use_colnames=True)
    print("--- 頻繁項集探索 (前 5 筆) ---")
    print(frequent_itemsets.head())

    # 步驟 2: 從頻繁項集產生關聯規則
    rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=min_confidence)
    
    # 步驟 3: 篩選規則，僅保留結果 (consequents) 為 'HeartDisease' 的規則
    # 同時確保結果只有 'HeartDisease' 這一項，避免如 {A} -> {HeartDisease, B} 這類較複雜的規則
    rules = rules[rules['consequents'].apply(lambda x: 'HeartDisease' in str(x) and len(x) == 1)]
    
    # 步驟 4: 根據 lift 指標降序排列，找出關聯性最強的規則
    # lift > 1 表示正相關, 越大代表 X 的出現對 Y 的出現的提升效果越強
    rules = rules.sort_values(by='lift', ascending=False)

    print(f"\n找到 {len(rules)} 條以 HeartDisease=True 為結果的規則。")
    print("\n--- 關聯規則探索 (前 10 筆, 依 lift 排序) ---")
    print(rules.head(10))

    # --- 規則儲存 ---
    # 儲存所有找到的原始規則
    rules.to_csv(output_raw_path, index=False)
    print(f"\n所有原始規則已儲存至: {output_raw_path}")

    # 篩選出品質較高的規則 (lift > 1.5 且 confidence > 0.25)
    pruned_rules = rules[(rules['lift'] > 1.5) & (rules['confidence'] > 0.25)]
    pruned_rules.to_csv(output_pruned_path, index=False)
    print(f"篩選後的高品質規則已儲存至: {output_pruned_path}")

    # 挑選並儲存最具代表性的 5 條規則
    # 這裡的挑選是基於 lift, confidence 以及規則的簡潔性與可解釋性
    top5_rules_antecedents = [
        frozenset({'Stroke'}),
        frozenset({'DiffWalking', 'Diabetic'}),
        frozenset({'KidneyDisease'}),
        frozenset({'AgeCategory=Elderly', 'Diabetic', 'Sex=Male'}),
        frozenset({'DiffWalking'})
    ]
    top5_rules = rules[rules['antecedents'].isin(top5_rules_antecedents)]
    top5_rules.to_csv(output_top5_path, index=False)
    print(f"最具代表性的 Top 5 規則已儲存至: {output_top5_path}")


if __name__ == '__main__':
    # --- 命令列參數設定 ---
    # 允許使用者從外部傳入參數，增加腳本的靈活性
    parser = argparse.ArgumentParser(description="從心臟病資料集挖掘關聯規則")
    parser.add_argument('--min_support', type=float, default=0.01, help='FP-Growth 演算法的最小支持度')
    parser.add_argument('--min_confidence', type=float, default=0.2, help='關聯規則的最小信賴度')
    args = parser.parse_args()

    mine_association_rules(args.min_support, args.min_confidence)
