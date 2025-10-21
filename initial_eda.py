import pandas as pd
import os

def initial_eda():
    """
    對心臟病資料集進行初步的探索性資料分析 (EDA)。
    """
    # 使用 os.path.join 組合路徑，確保跨平台相容性
    input_path = os.path.join('.datasets', 'heart_2020_cleaned.csv')
    
    # 讀取 CSV 資料集
    df = pd.read_csv(input_path)
    
    # 顯示資料集基本資訊
    print("--- 資料集頭部 (前 5 筆) ---")
    print(df.head())
    print("\n--- 資料集資訊 (欄位、型態、缺失值) ---")
    df.info()
    print("\n--- 數值欄位描述性統計 ---")
    print(df.describe())
    print("\n--- 分類欄位的值分佈 ---")
    # 遍歷所有 object 型態的欄位，並顯示其值的計數
    for col in df.select_dtypes(include=['object']).columns:
        print(f"\n--- {col} ---")
        print(df[col].value_counts())

if __name__ == '__main__':
    initial_eda()

