# 🔶 NexusFlow Titan v10.0 | Enterprise ERP System

![Status](https://img.shields.io/badge/Status-Production-orange) ![Docker](https://img.shields.io/badge/Docker-Containerized-blue) ![Python](https://img.shields.io/badge/Python-3.9-green)

**NexusFlow Titan** is an industry-grade Supply Chain Management System featuring AI-driven demand forecasting, automated procurement workflows, and real-time financial analytics.

## 🚀 Key Features

### 🧠 Intelligent Operations
* **Predictive Stockouts:** Uses Moving Average (SMA) algorithms to predict inventory depletion.
* **Smart Replenishment:** Automatically generates Purchase Orders based on Min/Max logic and Lead Times.

### 🏭 Enterprise Architecture
* **Role-Based Access Control (RBAC):** Secure login for Admins, Managers, and Procurement Officers.
* **Audit Trails:** Immutable ledger tracking every stock change, login, and transaction.
* **Multi-Warehouse Logic:** Manage stock across Main Warehouse and Storefronts.

### 📊 Advanced Analytics
* **Vendor Scorecards:** Rate suppliers based on Reliability vs. Speed.
* **Financial Velocity:** Real-time calculation of Gross Margin, COGS, and Profit Potential.

## 🛠️ Tech Stack
* **Frontend:** Streamlit (Custom CSS "Titan" Theme)
* **Backend:** Python 3.9
* **Database:** SQLite (Auto-Migrating Schema)
* **Containerization:** Docker

## 📦 How to Run

### Option 1: Docker (Recommended)
Run the application in a secure container:
```bash
docker build -t nexusflow .
docker run -p 8501:8501 nexusflow