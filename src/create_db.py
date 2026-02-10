# src/create_db.py
import pandas as pd
import random
from datetime import datetime, timedelta
# FIX: Added 'src.' so Python finds the file correctly
from src.database import SessionLocal, Product, Sale, Supplier, PurchaseOrder, init_db

def create_fake_data():
    init_db()
    session = SessionLocal()

    # 1. Create Suppliers
    suppliers = [
        Supplier(name="TechGlobal Inc", contact_email="orders@techglobal.com", phone="555-0199", reliability_score=4.8, lead_time_days=5),
        Supplier(name="FastChip Logistics", contact_email="sales@fastchip.com", phone="555-0234", reliability_score=3.5, lead_time_days=14),
        Supplier(name="ScreenMasters Ltd", contact_email="contact@screenmasters.uk", phone="555-0888", reliability_score=4.2, lead_time_days=7),
        Supplier(name="UniParts Wholesale", contact_email="b2b@uniparts.com", phone="555-0555", reliability_score=4.9, lead_time_days=3),
    ]
    session.add_all(suppliers)
    session.commit()
    print("✅ Created 4 Suppliers")

    # 2. Create Products (Linked to Suppliers)
    products_data = [
        {"name": "Gaming Laptop X1", "cat": "Laptops", "cost": 800, "price": 1200, "stock": 45, "sup_id": 1},
        {"name": "Office Laptop Pro", "cat": "Laptops", "cost": 600, "price": 900, "stock": 120, "sup_id": 1},
        {"name": "4K Monitor 27in", "cat": "Monitors", "cost": 250, "price": 450, "stock": 30, "sup_id": 3},
        {"name": "Wireless Mouse", "cat": "Accessories", "cost": 15, "price": 40, "stock": 500, "sup_id": 2},
        {"name": "Mech Keyboard", "cat": "Accessories", "cost": 45, "price": 90, "stock": 85, "sup_id": 2},
        {"name": "USB-C Hub", "cat": "Accessories", "cost": 10, "price": 35, "stock": 200, "sup_id": 4},
        {"name": "GPU RTX 4090", "cat": "Components", "cost": 1200, "price": 1800, "stock": 8, "sup_id": 1},
        {"name": "CPU i9-14900K", "cat": "Components", "cost": 400, "price": 650, "stock": 15, "sup_id": 2},
    ]

    prod_objs = []
    for p in products_data:
        prod = Product(
            name=p["name"], category=p["cat"], 
            cost_price=p["cost"], selling_price=p["price"], 
            current_stock=p["stock"], supplier_id=p["sup_id"]
        )
        prod_objs.append(prod)
    
    session.add_all(prod_objs)
    session.commit()
    print("✅ Created 8 Products linked to Suppliers")

    # 3. Create Sales History
    sales_objs = []
    for _ in range(200): # 200 fake transactions
        date = datetime.now() - timedelta(days=random.randint(0, 60))
        prod = random.choice(prod_objs)
        qty = random.randint(1, 5)
        sale = Sale(product_id=prod.id, quantity=qty, revenue=qty * prod.selling_price, date=date)
        sales_objs.append(sale)
    
    session.add_all(sales_objs)
    session.commit()
    print("✅ Created 200 Sales Records")

    # 4. Create Active Purchase Orders
    pos = [
        PurchaseOrder(product_id=1, supplier_id=1, quantity=50, status="In Transit", order_date=datetime.now()-timedelta(days=2), expected_date=datetime.now()+timedelta(days=3)),
        PurchaseOrder(product_id=7, supplier_id=1, quantity=10, status="Pending", order_date=datetime.now(), expected_date=datetime.now()+timedelta(days=5)),
        PurchaseOrder(product_id=4, supplier_id=2, quantity=200, status="Received", order_date=datetime.now()-timedelta(days=10), expected_date=datetime.now()-timedelta(days=1)),
    ]
    session.add_all(pos)
    session.commit()
    print("✅ Created 3 Purchase Orders")

    session.close()
    print("🚀 Data Generation Complete!")

if __name__ == "__main__":
    create_fake_data()