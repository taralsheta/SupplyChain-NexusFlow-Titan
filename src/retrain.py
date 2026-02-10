# src/retrain.py
import pandas as pd
import sqlite3
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
import os

def retrain_model():
    print("🧠 Connecting to SQL Database...")
    
    # 1. Fetch Data from SQL (The Single Source of Truth)
    conn = sqlite3.connect('data/supply_chain.db')
    
    # We join Sales and Products tables to get the Product Name
    query = """
        SELECT 
            s.date, 
            s.quantity, 
            p.name as product_name 
        FROM sales s
        JOIN products p ON s.product_id = p.id
    """
    df = pd.read_sql(query, conn)
    conn.close()
    
    print(f"✅ Loaded {len(df)} transactions from Database.")

    # 2. Feature Engineering
    df['date'] = pd.to_datetime(df['date'])
    df['DayOfWeek'] = df['date'].dt.dayofweek
    df['Month'] = df['date'].dt.month
    df['Day'] = df['date'].dt.day
    df['IsWeekend'] = df['DayOfWeek'].apply(lambda x: 1 if x >= 5 else 0)

    # 3. Create a NEW Product Map based on DB names
    # This ensures the model knows 'Gaming Laptop X1' exists
    unique_products = df['product_name'].unique()
    product_map = {name: i for i, name in enumerate(unique_products)}
    
    df['Product_ID_Num'] = df['product_name'].map(product_map)

    # 4. Training
    features = ['DayOfWeek', 'Month', 'Day', 'IsWeekend', 'Product_ID_Num']
    X = df[features]
    y = df['quantity']

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    print("💪 Model Retrained on latest DB data.")

    # 5. Save Artifacts
    os.makedirs('models', exist_ok=True)
    joblib.dump(model, 'models/sales_model.pkl')
    joblib.dump(product_map, 'models/product_map.pkl')
    
    print(f"✅ New Model Saved! It now recognizes: {list(product_map.keys())}")

if __name__ == "__main__":
    retrain_model()