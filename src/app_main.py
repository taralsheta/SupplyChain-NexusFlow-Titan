# src/app_main.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import time
import hashlib
from datetime import datetime, timedelta

# --- 1. CONFIGURATION ---
st.set_page_config(
    page_title="NexusFlow Titan v10", 
    page_icon="🟧", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- 2. THEME (Titan Orange) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=Inter:wght@300;400;600&display=swap');
    :root { --titan-orange: #f97316; --titan-dark: #18181b; }
    .stApp { background: linear-gradient(135deg, #e4e4e7 0%, #f4f4f5 100%); font-family: 'Inter', sans-serif; }
    section[data-testid="stSidebar"] { background: linear-gradient(180deg, #09090b 0%, #18181b 100%); border-right: 1px solid #27272a; }
    h1, h2, h3 { font-family: 'Rajdhani', sans-serif; color: #18181b; text-transform: uppercase; }
    div[data-testid="metric-container"] { background: white; border-left: 5px solid var(--titan-orange); border-radius: 6px; padding: 15px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); }
    .stButton > button { background: linear-gradient(90deg, #f97316 0%, #ea580c 100%); color: white; border: none; font-weight: 600; text-transform: uppercase; }
</style>
""", unsafe_allow_html=True)

# --- 3. DATABASE ENGINE ---

def get_db_connection():
    conn = sqlite3.connect('data/supply_chain.db', check_same_thread=False, isolation_level=None)
    conn.execute("PRAGMA foreign_keys = ON") 
    conn.row_factory = sqlite3.Row 
    return conn

def hash_pass(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def init_system():
    conn = get_db_connection()
    conn.execute("""CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, role TEXT, full_name TEXT)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, user TEXT, action TEXT, details TEXT)""")
    
    # SCHEMA MIGRATION: Add Reorder Point & Location
    try:
        conn.execute("ALTER TABLE products ADD COLUMN reorder_point INTEGER DEFAULT 15")
    except: pass 
    try:
        conn.execute("ALTER TABLE products ADD COLUMN location TEXT DEFAULT 'Main Warehouse'")
    except: pass
    
    # SEED DATA
    try:
        conn.execute("INSERT INTO users VALUES (?, ?, ?, ?)", ('admin', hash_pass('admin123'), 'Admin', 'System Administrator'))
        conn.execute("INSERT INTO users VALUES (?, ?, ?, ?)", ('manager', hash_pass('pass123'), 'Warehouse Manager', 'Mike Ops'))
        conn.execute("INSERT INTO users VALUES (?, ?, ?, ?)", ('buyer', hash_pass('buy123'), 'Procurement Officer', 'Sarah Buyer'))
    except: pass
    conn.close()

init_system()

# --- 4. DATA SYNC & INTELLIGENCE ---

def sync_data():
    conn = get_db_connection()
    # 1. Raw Data
    st.session_state['inventory'] = pd.read_sql("SELECT * FROM products ORDER BY id ASC", conn)
    st.session_state['sales'] = pd.read_sql("SELECT * FROM sales", conn)
    st.session_state['suppliers'] = pd.read_sql("SELECT * FROM suppliers", conn)
    st.session_state['pos'] = pd.read_sql("SELECT po.id, p.name as product, s.name as supplier, po.quantity, po.status, po.order_date FROM purchase_orders po JOIN products p ON po.product_id = p.id JOIN suppliers s ON po.supplier_id = s.id ORDER BY po.order_date DESC", conn)
    st.session_state['audit'] = pd.read_sql("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 100", conn)
    
    # 2. INTELLIGENCE LAYER: FORECASTING
    # Calculate Simple Moving Average (SMA) for sales velocity
    sales = st.session_state['sales']
    sales['date'] = pd.to_datetime(sales['date'])
    # Group by product and calculate daily avg sales
    daily_sales = sales.groupby('product_id')['quantity'].sum() / 30 # Approx monthly rate
    
    # Merge into inventory dataframe for analysis
    inv = st.session_state['inventory']
    inv['velocity'] = inv['id'].map(daily_sales).fillna(0)
    inv['days_coverage'] = inv['current_stock'] / inv['velocity'].replace(0, 0.1) # Avoid div/0
    
    st.session_state['inventory_smart'] = inv
    
    conn.close()

if 'inventory' not in st.session_state:
    if st.session_state.get('user'): sync_data()

def log_audit(user, action, details):
    conn = get_db_connection()
    conn.execute("INSERT INTO audit_logs (user, action, details) VALUES (?, ?, ?)", (user, action, details))
    conn.close()

# --- 5. AUTH & LOGIC ---

def login(u, p):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE username = ? AND password = ?", (u, hash_pass(p))).fetchone()
    conn.close()
    return user

def update_inventory_batch(df_edited, username):
    conn = get_db_connection()
    cursor = conn.cursor()
    changes = 0
    for index, row in df_edited.iterrows():
        orig = st.session_state['inventory'].iloc[index]
        if (row['current_stock'] != orig['current_stock'] or 
            row['reorder_point'] != orig['reorder_point'] or 
            row['location'] != orig['location']):
            
            cursor.execute("UPDATE products SET current_stock=?, reorder_point=?, location=?, cost_price=?, selling_price=? WHERE id=?", 
                          (row['current_stock'], row['reorder_point'], row['location'], row['cost_price'], row['selling_price'], row['id']))
            changes += 1
    conn.close()
    if changes > 0:
        log_audit(username, "Inventory Update", f"Modified {changes} items")
        sync_data()
        return True
    return False

# --- 6. UI ---

if 'user' not in st.session_state: st.session_state['user'] = None

if not st.session_state['user']:
    c1, c2, c3 = st.columns([1, 1, 1])
    with c2:
        st.markdown("<br><br><h1 style='text-align: center; color: #f97316;'>NEXUS TITAN</h1>", unsafe_allow_html=True)
        with st.form("login"):
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            if st.form_submit_button("LOGIN", type="primary", use_container_width=True):
                user = login(u, p)
                if user:
                    st.session_state['user'] = dict(user)
                    st.rerun()
                else:
                    st.error("Invalid Credentials")

else:
    user = st.session_state['user']
    role = user['role']
    
    with st.sidebar:
        st.title("🔶 NEXUS TITAN")
        st.caption("v10.0 INTELLIGENCE")
        st.markdown(f"**User:** {user['full_name']} ({role})")
        st.divider()
        
        opts = ["Command Center"]
        if role in ['Admin', 'Warehouse Manager']: opts.append("Inventory Master")
        if role in ['Admin', 'Procurement Officer']: opts.append("Procurement Hub")
        if role in ['Admin', 'Analyst']: opts.append("Vendor Analytics") # NEW
        if role == 'Admin': opts.append("System Audit")
        
        menu = st.radio("MODULES", opts)
        st.divider()
        if st.button("LOGOUT"):
            st.session_state['user'] = None
            st.rerun()
            
    if 'inventory' not in st.session_state: sync_data()

    # --- MODULE 1: COMMAND CENTER (Smart) ---
    if menu == "Command Center":
        st.markdown(f"# 🚀 Command Center")
        
        df = st.session_state['inventory_smart']
        
        # Smart KPIs
        val = (df['current_stock'] * df['cost_price']).sum()
        stockouts = len(df[df['current_stock'] == 0])
        # Forecast: Items running out in < 7 days
        risk_forecast = len(df[(df['days_coverage'] < 7) & (df['current_stock'] > 0)])
        
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Asset Value", f"${val:,.0f}")
        c2.metric("Total SKUs", f"{len(df)}")
        c3.metric("Stockouts", f"{stockouts}", delta_color="inverse")
        c4.metric("Forecast Risk (7 Days)", f"{risk_forecast}", "Will run out soon", delta_color="inverse")
        
        st.markdown("---")
        
        # Dual-Axis Forecast Chart
        c_main, c_side = st.columns([2, 1])
        with c_main:
            st.subheader("Inventory Coverage Heatmap")
            # Treemap showing Value vs Coverage (Risk)
            fig = px.treemap(df, path=['category', 'name'], values='current_stock', 
                             color='days_coverage', color_continuous_scale='RdYlGn', range_color=[0, 30],
                             title="Size = Stock | Color = Days Coverage (Red = Danger)")
            st.plotly_chart(fig, use_container_width=True)
            
        with c_side:
            st.subheader("Top Replenishment Risks")
            risks = df[df['days_coverage'] < 10][['name', 'days_coverage']].sort_values('days_coverage')
            if not risks.empty:
                st.dataframe(risks.style.format({"days_coverage": "{:.1f} Days"}), use_container_width=True, hide_index=True)
            else:
                st.success("All items have >10 days coverage.")

    # --- MODULE 2: INVENTORY MASTER (Location + Forecast) ---
    elif menu == "Inventory Master":
        st.markdown("# 📦 Inventory Master")
        
        df = st.session_state['inventory_smart']
        
        # FILTERS
        c_f1, c_f2 = st.columns(2)
        with c_f1: cat = st.selectbox("Category", ["All"] + list(df['category'].unique()))
        with c_f2: loc = st.selectbox("Location", ["All"] + list(df['location'].unique()))
        
        view_df = df.copy()
        if cat != "All": view_df = view_df[view_df['category'] == cat]
        if loc != "All": view_df = view_df[view_df['location'] == loc]

        tab1, tab2 = st.tabs(["📝 Operations", "🧠 Planning View"])
        
        with tab1:
            edited_df = st.data_editor(
                view_df,
                key="stock_edit",
                use_container_width=True,
                hide_index=True,
                column_config={
                    "id": st.column_config.NumberColumn("ID", disabled=True, width="small"),
                    "current_stock": st.column_config.ProgressColumn("Stock", format="%f", min_value=0, max_value=500),
                    "velocity": st.column_config.NumberColumn("Sales/Day", disabled=True, format="%.1f"),
                }
            )
            if st.button("💾 SAVE CHANGES", type="primary"):
                if update_inventory_batch(edited_df, user['username']):
                    st.success("Stock Updated")
                    time.sleep(1)
                    st.rerun()
                    
        with tab2:
            st.info("💡 'Days Coverage' predicts when stock will hit zero based on sales history.")
            st.dataframe(
                view_df[['name', 'current_stock', 'velocity', 'days_coverage', 'reorder_point']].sort_values('days_coverage'),
                use_container_width=True,
                hide_index=True,
                column_config={"days_coverage": st.column_config.NumberColumn("Days Left", format="%.1f")}
            )

    # --- MODULE 3: PROCUREMENT HUB (Smart Replenish) ---
    elif menu == "Procurement Hub":
        st.markdown("# 🚢 Procurement Hub")
        
        tab_smart, tab_list, tab_new = st.tabs(["🧠 Smart Replenishment", "📦 Active Orders", "➕ Manual Order"])
        
        with tab_smart:
            st.subheader("Recommended Purchases (Min/Max Logic)")
            df_inv = st.session_state['inventory_smart']
            # Logic: Stock <= Reorder Point OR Coverage < 7 days
            suggestions = df_inv[(df_inv['current_stock'] <= df_inv['reorder_point'])].copy()
            
            if not suggestions.empty:
                suggestions['suggested_buy'] = (suggestions['reorder_point'] * 3) - suggestions['current_stock']
                st.dataframe(suggestions[['name', 'current_stock', 'reorder_point', 'suggested_buy']], use_container_width=True, hide_index=True)
                
                c1, c2 = st.columns(2)
                with c1: target = st.selectbox("Select Item", suggestions['name'])
                with c2: 
                    def_qty = int(suggestions[suggestions['name']==target].iloc[0]['suggested_buy'])
                    qty = st.number_input("Order Qty", value=def_qty)
                    
                if st.button("🚀 EXECUTE SMART ORDER", type="primary"):
                    row = suggestions[suggestions['name'] == target].iloc[0]
                    conn = get_db_connection()
                    conn.execute("INSERT INTO purchase_orders (product_id, supplier_id, quantity, status, order_date) VALUES (?, ?, ?, 'Pending', ?)", 
                                (int(row['id']), int(row['supplier_id']), int(qty), datetime.now()))
                    conn.close()
                    log_audit(user['username'], "Smart Order", f"Auto-PO for {target}")
                    sync_data()
                    st.success("PO Created!")
                    time.sleep(1)
                    st.rerun()
            else:
                st.success("✅ No replenishment needed.")

        with tab_list:
            df_po = st.session_state['pos']
            st.dataframe(df_po, use_container_width=True, hide_index=True)
            pending = df_po[df_po['status'] != 'Received']
            if not pending.empty:
                po_id = st.selectbox("Receive PO", pending['id'])
                if st.button("✅ Receive Stock"):
                    row = pending[pending['id'] == po_id].iloc[0]
                    conn = get_db_connection()
                    conn.execute("UPDATE purchase_orders SET status='Received' WHERE id=?", (po_id,))
                    pid = conn.execute("SELECT id FROM products WHERE name=?", (row['product'],)).fetchone()[0]
                    conn.execute("UPDATE products SET current_stock = current_stock + ? WHERE id=?", (row['quantity'], pid))
                    conn.close()
                    sync_data()
                    st.balloons()
                    time.sleep(1)
                    st.rerun()

        with tab_new:
            with st.form("manual_po"):
                p_sel = st.selectbox("Product", st.session_state['inventory']['name'])
                q_in = st.number_input("Qty", value=50)
                if st.form_submit_button("Submit Order"):
                    conn = get_db_connection()
                    pid = conn.execute("SELECT id FROM products WHERE name=?", (p_sel,)).fetchone()[0]
                    conn.execute("INSERT INTO purchase_orders (product_id, supplier_id, quantity, status, order_date) VALUES (?, 1, ?, 'Pending', ?)", (pid, q_in, datetime.now()))
                    conn.close()
                    sync_data()
                    st.success("Order Placed")
                    time.sleep(1)
                    st.rerun()

    # --- MODULE 4: VENDOR ANALYTICS (NEW) ---
    elif menu == "Vendor Analytics":
        st.markdown("# 📊 Vendor Scorecard")
        
        df_sup = st.session_state['suppliers']
        df_po = st.session_state['pos']
        
        # Calculate Vendor Volume
        vol = df_po.groupby('supplier')['quantity'].sum().reset_index()
        df_sup = df_sup.merge(vol, left_on='name', right_on='supplier', how='left').fillna(0)
        
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Reliability vs. Lead Time")
            fig = px.scatter(df_sup, x='lead_time_days', y='reliability_score', size='quantity', color='name',
                             title="Top Right = Best Vendors", labels={'quantity':'Total Volume'})
            st.plotly_chart(fig, use_container_width=True)
            
        with c2:
            st.subheader("Vendor Volume Share")
            fig2 = px.pie(df_sup, values='quantity', names='name', hole=0.4)
            st.plotly_chart(fig2, use_container_width=True)
            
        st.dataframe(df_sup[['name', 'reliability_score', 'lead_time_days', 'quantity']], use_container_width=True)

    # --- AUDIT ---
    elif menu == "System Audit":
        st.markdown("# 🛡️ Audit Log")
        st.dataframe(st.session_state['audit'], use_container_width=True)