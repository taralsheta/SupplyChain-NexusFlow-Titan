# src/generator.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_mock_data(num_days=365):
    """
    Simulates sales data for a retail store to mimic a real-world scenario.
    """
    print("🏭 Generating realistic industry data...")
    
    dates = pd.date_range(end=datetime.today(), periods=num_days)
    data = []

    # Let's simulate 3 different products with different behaviors
    products = ['Laptop_Pro', 'Gaming_Mouse', 'USB_C_Cable']
    
    for product in products:
        base_demand = np.random.randint(50, 200) # Base sales volume
        
        for date in dates:
            # 1. Weekly Seasonality: Sales spike on weekends (Friday=4, Saturday=5, Sunday=6)
            weekend_boost = 1.2 if date.dayofweek >= 4 else 1.0
            
            # 2. Yearly Trend: A generic sine wave to simulate seasons
            time_idx = date.dayofyear
            seasonal_effect = 1 + 0.3 * np.sin(2 * np.pi * time_idx / 365)
            
            # 3. Random Noise: Real world isn't perfect (weather, luck)
            noise = np.random.normal(0, 10) 
            
            # Calculate final sales
            sales = int((base_demand * weekend_boost * seasonal_effect) + noise)
            sales = max(0, sales) # Cannot have negative sales
            
            data.append([date, product, sales, base_demand, weekend_boost])

    df = pd.DataFrame(data, columns=['Date', 'Product_ID', 'Sales_Qty', 'Base_Demand', 'Weekend_Factor'])
    
    # Save to a generic CSV for now (later we will use SQL)
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/store_transactions.csv', index=False)
    print(f"✅ Success! {len(df)} records generated in 'data/store_transactions.csv'.")
    return df

if __name__ == "__main__":
    generate_mock_data()