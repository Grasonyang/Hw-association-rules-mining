import pandas as pd
from mlxtend.frequent_patterns import fpgrowth, association_rules
import os
import argparse
import csv

def mine_association_rules(min_support, min_confidence, auto_tune=False):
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

    # 步驟 2: 從頻繁項集產生關聯規則（初次嘗試使用傳入的 min_confidence）
    def contains_heart_in_consequents(s):
        # s 通常是 frozenset，內含 item 名稱或分割字串；嘗試多種字串比對以提高健壯性
        try:
            for item in s:
                si = str(item)
                if 'HeartDisease' in si or si == 'True' or si == 'HeartDisease=True':
                    return True
        except Exception:
            return False
        return False

    # helper: 產生規則並回傳排序後的 rules 與只包含 HeartDisease 的子集 hd_rules
    def gen_rules(conf_thresh):
        r = association_rules(frequent_itemsets, metric="confidence", min_threshold=conf_thresh)
        r_sorted = r.sort_values(by=['lift', 'confidence'], ascending=[False, False])
        hd = r_sorted[r_sorted['consequents'].apply(lambda x: contains_heart_in_consequents(x))]
        return r_sorted, hd

    # 先用傳入門檻產生規則
    rules, hd_rules = gen_rules(min_confidence)

    # 若使用者要求 auto_tune，且目前找到的 HeartDisease 規則小於 5，則逐步降低 confidence 嘗試
    if auto_tune:
        tried = [min_confidence]
        attempts = [0.25, 0.2, 0.15, 0.1]
        print(f"\nauto_tune 已啟用，初始 min_confidence={min_confidence}，將嘗試其他門檻: {attempts}")
        for c in attempts:
            if len(hd_rules) >= 5:
                break
            if c in tried:
                continue
            print(f"嘗試 min_confidence={c} ...")
            rules_try, hd_try = gen_rules(c)
            print(f"  產生規則數: {len(rules_try)}, 包含 HeartDisease 的規則數: {len(hd_try)}")
            tried.append(c)
            if len(hd_try) >= 5:
                rules, hd_rules = rules_try, hd_try
                print(f"找到 >=5 筆 HeartDisease 規則（min_confidence={c}）")
                break

    print(f"\n總共產生規則數: {len(rules)}; 其中包含 HeartDisease 的規則數: {len(hd_rules)}")
    print("\n--- 關聯規則探索 (前 10 筆, 依 lift、confidence 排序) ---")
    print(rules.head(10))

    # --- 規則儲存 ---
    # 儲存所有找到的原始規則
    rules.to_csv(output_raw_path, index=False)
    print(f"\n所有原始規則已儲存至: {output_raw_path}")

    # 儲存所有包含 HeartDisease 的規則（debug 用）
    hd_debug_path = os.path.join('.datasets', 'hd_rules_debug.csv')
    if len(hd_rules) > 0:
        hd_rules.to_csv(hd_debug_path, index=False)
        print(f"包含 HeartDisease 的規則已儲存至: {hd_debug_path}")
    else:
        # 若沒有找到，仍輸出空檔與提示
        with open(hd_debug_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['antecedents','consequents','antecedent support','consequent support','support','confidence','lift'])
        print(f"未找到包含 HeartDisease 的規則；已建立空的 debug 檔: {hd_debug_path}")

    # 篩選出品質較高的規則 (lift > 1.5 且 confidence > 0.25)
    pruned_rules = rules[(rules['lift'] > 1.5) & (rules['confidence'] > 0.25)]
    pruned_rules.to_csv(output_pruned_path, index=False)
    print(f"篩選後的高品質規則已儲存至: {output_pruned_path}")

    # 若有 HeartDisease 相關規則，從中挑選最具代表性的前 5 條，否則從所有規則選 top5（仍可能為空）
    if len(hd_rules) > 0:
        top5_rules = hd_rules.head(5)
    else:
        top5_rules = rules.head(5)
    top5_rules.to_csv(output_top5_path, index=False)
    print("最具代表性的 Top 5 規則（依 lift、confidence 排序）如下：")
    print(top5_rules)
    print(f"最具代表性的 Top 5 規則已儲存至: {output_top5_path}")


if __name__ == '__main__':
    # --- 命令列參數設定 ---
    # 允許使用者從外部傳入參數，增加腳本的靈活性
    parser = argparse.ArgumentParser(description="從心臟病資料集挖掘關聯規則")
    parser.add_argument('--min_support', type=float, default=0.05, help='FP-Growth 演算法的最小支持度（預設提高以縮短執行時間）')
    parser.add_argument('--min_confidence', type=float, default=0.3, help='關聯規則的最小信賴度（預設提高以縮短執行時間）')
    parser.add_argument('--auto_tune', action='store_true', help='若找不到足夠的 HeartDisease 規則，自動降低 confidence 嘗試找到至少 5 筆')
    args = parser.parse_args()

    mine_association_rules(args.min_support, args.min_confidence, auto_tune=args.auto_tune)
