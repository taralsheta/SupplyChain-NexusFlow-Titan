# src/database.py
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    category = Column(String)
    cost_price = Column(Float)
    selling_price = Column(Float)
    current_stock = Column(Integer)
    # New: Link to a Supplier
    supplier_id = Column(Integer, ForeignKey('suppliers.id'))

class Sale(Base):
    __tablename__ = 'sales'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    quantity = Column(Integer)
    revenue = Column(Float)
    date = Column(DateTime)

# --- NEW DATA PILLAR 1: SUPPLIERS ---
class Supplier(Base):
    __tablename__ = 'suppliers'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    contact_email = Column(String)
    phone = Column(String)
    reliability_score = Column(Float) # 1.0 to 5.0 rating
    lead_time_days = Column(Integer)  # How fast they deliver

# --- NEW DATA PILLAR 2: PURCHASE ORDERS ---
class PurchaseOrder(Base):
    __tablename__ = 'purchase_orders'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    supplier_id = Column(Integer, ForeignKey('suppliers.id'))
    quantity = Column(Integer)
    status = Column(String) # 'Pending', 'In Transit', 'Received'
    order_date = Column(DateTime)
    expected_date = Column(DateTime)

# Database Setup
DATABASE_URL = "sqlite:///./data/supply_chain.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(engine)

if __name__ == "__main__":
    init_db()
    print("✅ Database Schema Upgraded: Added Suppliers & Purchase Orders.")