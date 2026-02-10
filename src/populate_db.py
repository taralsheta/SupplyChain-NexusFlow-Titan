# src/populate_db.py
import random
from datetime import datetime, timedelta
import numpy as np
from src.database import SessionLocal, init_db, Product, Sale

def populate_data():
    init_db() # Ensure tables exist
    session = SessionLocal()
    
    # 1. Create Real-World Products (Electronics Category)
    # We define Cost vs Price to calculate Profit later
    products_data = [
        {"name": "Gaming Laptop X1", "cat": "Laptops", "cost": 800, "price": 1200, "lead": 14},
        {"name": "Wireless Mouse M3", "cat": "Accessories", "cost": 15, "price": 45, "lead": 3},
        {"name": "4K Monitor Pro", "cat": "Monitors", "cost": 250, "price": 400, "lead": 7},
        {"name": "Mech Keyboard RGB", "cat": "Accessories", "cost": 40, "price": 90, "lead": 5},
        {"name": "USB-C Hub Multi", "cat": "Accessories", "cost": 10, "price": 35, "lead": 2},
    ]

    print("🏭 Manufacturing Products...")
    db_products = []
    for p in products_data:
        # Check if exists
        existing = session.query(Product).filter_by(name=p["name"]).first()
        if not existing:
            new_p = Product(
                name=p["name"],
                category=p["cat"],
                cost_price=p["cost"],
                selling_price=p["price"],
                supplier_lead_time=p["lead"],
                current_stock=random.randint(50, 200) # Random starting stock
            )
            session.add(new_p)
            db_products.append(new_p)
    
    session.commit()
    
    # Reload products to get their IDs
    all_products = session.query(Product).all()

    # 2. Simulate 365 Days of Sales
    print("📈 Simulating 1 Year of Transactions...")
    
    start_date = datetime.now() - timedelta(days=365)
    sales_batch = []
    
    for day_offset in range(365):
        current_date = start_date + timedelta(days=day_offset)
        is_weekend = current_date.weekday() >= 5
        
        for product in all_products:
            # Complex Demand Logic
            base_demand = 5 if product.category == "Laptops" else 20
            
            # Weekend Multiplier
            if is_weekend:
                daily_demand = int(np.random.normal(base_demand * 1.5, base_demand * 0.2))
            else:
                daily_demand = int(np.random.normal(base_demand, base_demand * 0.2))
            
            # Seasonality (Sine wave)
            seasonality = 1 + 0.3 * np.sin(2 * np.pi * day_offset / 365)
            daily_demand = int(daily_demand * seasonality)
            
            # Clip negative values
            daily_demand = max(0, daily_demand)
            
            if daily_demand > 0:
                sale = Sale(
                    product_id=product.id,
                    date=current_date.date(),
                    quantity=daily_demand,
                    revenue=daily_demand * product.selling_price
                )
                sales_batch.append(sale)

    session.bulk_save_objects(sales_batch)
    session.commit()
    print(f"✅ Success! Generated {len(sales_batch)} transaction records.")

if __name__ == "__main__":
    populate_data()