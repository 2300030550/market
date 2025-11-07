# Quick Start Guide

## 🚀 Run the Application

### ⚡ Fastest Way (Recommended)

**Just run this one command:**
```powershell
.\run.ps1
```
This handles everything: creates virtual environment, installs dependencies, and starts both servers!

### 📋 Step-by-Step with Virtual Environment

**Step 1: Setup (First Time Only)**
```powershell
.\setup.ps1
```
This creates a virtual environment and installs all dependencies.

**Step 2: Start the Application**
```powershell
.\start_with_venv.ps1
```
OR
```powershell
start_with_venv.bat
```

✅ Backend running at: http://localhost:8000
✅ Frontend running at: http://localhost:8501

### 🔧 Manual Setup (Without Virtual Environment)

**Step 1: Install Backend Dependencies**
```powershell
cd backend
pip install -r requirements.txt
```

**Step 2: Install Frontend Dependencies**
```powershell
cd frontend
pip install -r requirements.txt
```

**Step 3: Start Backend**
```powershell
cd backend
python -m uvicorn main:app --reload
```

**Step 4: Start Frontend (New Terminal)**
```powershell
cd frontend
streamlit run app.py
```

## 💬 Try These Queries

Once the app is running, try these in the chat:

1. "Show me the top 5 bundle ideas"
2. "What products are often bought with HEART"
3. "Show me popular items"
4. "Give me insights about the data"

## 🎯 Quick Actions

Use the sidebar buttons:
- 📦 Show Top 5 Bundles
- 📈 Show Insights
- 🏆 Show Popular Items

## 💰 Calculate Bundle Price

1. Go to "Bundle Pricing" in sidebar
2. Enter item names (one per line)
3. Choose pricing strategy
4. Click "Calculate Price"

## 📥 Export Data

Click "Export Bundles to CSV" in sidebar to download recommendations.

---

**Need help?** Check the full README.md for detailed documentation.
