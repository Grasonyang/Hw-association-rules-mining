import pandas as pd
import os

def preprocess_data():
    """
    對心臟病資料集進行預處理，以符合關聯規則挖掘的需求。
    """
    # --- 路徑定義 ---
    # 使用 os.path.join 組合路徑，確保跨平台相容性
    input_path = os.path.join('.datasets', 'heart_2020_cleaned.csv')
    output_path = os.path.join('.datasets', 'preprocessed_heart_data.csv')

    # --- 資料讀取 ---
    df = pd.read_csv(input_path)

    # --- 特徵工程與轉換 ---
    # 步驟 1: 根據 GEMINI.md 的規劃，移除主觀判斷或與挖掘目標較無關的欄位
    df = df.drop(columns=['GenHealth', 'PhysicalHealth', 'MentalHealth'])

    # 步驟 2: 將 'Yes'/'No' 的二元欄位轉換為布林值 (True/False)
    for col in ['HeartDisease', 'Smoking', 'AlcoholDrinking', 'Stroke', 'DiffWalking', 'PhysicalActivity', 'Asthma', 'KidneyDisease', 'SkinCancer']:
        df[col] = df[col].apply(lambda x: True if x == 'Yes' else False)

    # 步驟 3: 簡化 'Diabetic' 欄位，將包含 'Yes' 的所有情況 (如懷孕期糖尿病) 都視為 True
    df['Diabetic'] = df['Diabetic'].apply(lambda x: 'Yes' if 'Yes' in x else 'No')
    df['Diabetic'] = df['Diabetic'].apply(lambda x: True if x == 'Yes' else False)

    # 步驟 4: 將 'AgeCategory' 年齡區間進行分箱，簡化為 '青年', '中年', '老年'
    def age_category(age):
        if age in ['18-24', '25-29', '30-34', '35-39']:
            return 'Youth'
        elif age in ['40-44', '45-49', '50-54', '55-59', '60-64']:
            return 'Middle-Age'
        else:
            return 'Elderly'
    df['AgeCategory'] = df['AgeCategory'].apply(age_category)

    # 步驟 5: 將連續數值欄位 (BMI, SleepTime) 進行分箱
    df['BMI_Category'] = pd.cut(df['BMI'], bins=[0, 18.5, 25, 30, 100], labels=['Underweight', 'Normal', 'Overweight', 'Obese'])
    df['SleepTime_Category'] = pd.cut(df['SleepTime'], bins=[0, 6, 9, 24], labels=['Short', 'Normal', 'Long'])
    df = df.drop(columns=['BMI', 'SleepTime']) # 移除原始數值欄位

    # 步驟 6: 對分類欄位進行 One-Hot 編碼，轉換為關聯規則所需的 "交易" 格式
    # 例如 Sex='Male' 會變成一個獨立的欄位 'Sex=Male'，值為 True 或 False
    df = pd.get_dummies(df, columns=['Sex', 'AgeCategory', 'Race', 'BMI_Category', 'SleepTime_Category'], prefix_sep='=')
    
    # 步驟 7: 確保所有欄位都是布林型態，以符合 mlxtend 的輸入要求
    for col in df.columns:
        if df[col].dtype != bool:
            df[col] = df[col].astype(bool)

    # --- 結果預覽與儲存 ---
    print("--- 前處理後資料預覽 ---")
    print(df.head())
    print("\n--- 前處理後資料資訊 ---")
    df.info()
    
    # 儲存前處理完成的資料
    df.to_csv(output_path, index=False)
    print(f"\n前處理完成的資料已儲存至: {output_path}")


if __name__ == '__main__':
    preprocess_data()
