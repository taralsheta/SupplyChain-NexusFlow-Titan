# src/api.py
import pandas as pd
import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime

# 1. Initialize the Appi
app = FastAPI(title="SupplyChain AI API", version="1.0")

# 2. Define the Input Format (The "Menu")
class SalesPredictionInput(BaseModel):
    date: str       # Format: "2024-10-05"
    product_id: str # Example: "Laptop_Pro"

# Global variables to hold our model
model = None
product_map = None

# 3. Load Model on Startup (The "Kitchen Prep")
@app.on_event("startup")
def load_artifacts():
    global model, product_map
    try:
        model = joblib.load("models/sales_model.pkl")
        product_map = joblib.load("models/product_map.pkl")
        print("✅ Model and Map Loaded Successfully!")
    except Exception as e:
        print(f"❌ Error loading model: {e}")

# 4. The Prediction Endpoint (The "Order")
@app.post("/predict")
def predict_sales(data: SalesPredictionInput):
    # check if model is loaded
    if not model or not product_map:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    # check if product exists
    if data.product_id not in product_map:
        raise HTTPException(status_code=400, detail=f"Unknown product: {data.product_id}")

    # A. Preprocessing (Convert Raw Input -> Model Features)
    # We must do exactly what we did in training.py!
    try:
        date_obj = datetime.strptime(data.date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

    day_of_week = date_obj.weekday()
    month = date_obj.month
    day = date_obj.day
    is_weekend = 1 if day_of_week >= 5 else 0
    product_num = product_map[data.product_id]

    # Create the feature list [DayOfWeek, Month, Day, IsWeekend, Product_ID_Num]
    features = [[day_of_week, month, day, is_weekend, product_num]]
    
    # B. Prediction
    prediction = model.predict(features)
    
    # C. Return Result
    return {
        "date": data.date,
        "product": data.product_id,
        "predicted_sales": int(prediction[0]), # Convert to integer
        "status": "success"
    }

# 5. Health Check (Just to see if server is running)
@app.get("/")
def home():
    return {"message": "SupplyChain AI API is Running!"}