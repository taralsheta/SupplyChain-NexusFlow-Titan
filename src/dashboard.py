# src/dashboard.py
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# 1. Setup the Page
st.set_page_config(page_title="SupplyChain AI", layout="wide")
st.title("🏭 SupplyChain AI: Demand Forecasting")
st.markdown("Predict sales for next week to optimize inventory.")

# 2. Sidebar Inputs
st.sidebar.header("Configuration")
selected_date = st.sidebar.date_input("Select Date for Prediction")
product_options = ["Laptop_Pro", "Gaming_Mouse", "USB_C_Cable"]
selected_product = st.sidebar.selectbox("Choose Product", product_options)

# 3. The "Predict" Button
if st.sidebar.button("Get Prediction"):
    # A. Prepare the message for the API
    payload = {
        "date": str(selected_date),
        "product_id": selected_product
    }
    
    # B. Call the API (Talk to the Waiter)
    try:
        response = requests.post("http://127.0.0.1:8000/predict", json=payload)
        
        if response.status_code == 200:
            result = response.json()
            prediction = result['predicted_sales']
            
            # C. Display Results nicely
            st.success("Prediction Received!")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric(label="Predicted Sales", value=f"{prediction} Units")
            with col2:
                # Mock logic for "Inventory Status" just to show UI potential
                if prediction > 150:
                    st.warning("⚠️ High Demand! Stock up soon.")
                else:
                    st.info("✅ Normal Demand levels.")
                    
        else:
            st.error("Error from API: " + response.text)
            
    except Exception as e:
        st.error(f"Failed to connect to API. Is it running? Error: {e}")

# 4. (Optional) Show Historical Data Visualization
st.divider()
st.subheader("Historical Trends")
try:
    # Load data directly for visualization (in real app, this might come from a DB)
    df = pd.read_csv('data/store_transactions.csv')
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Filter for the selected product
    product_df = df[df['Product_ID'] == selected_product]
    
    # Plot
    fig = px.line(product_df, x='Date', y='Sales_Qty', title=f"Sales History: {selected_product}")
    st.plotly_chart(fig, use_container_width=True)
    
except Exception as e:
    st.warning("Could not load historical data for visualization.")