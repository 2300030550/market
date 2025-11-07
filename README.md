# SKU Bundling Opportunity Finder (Market Basket Intelligence Agent)

A complete system for identifying product bundling opportunities using association rule mining, featuring a FastAPI backend and an interactive Streamlit chat interface.

## 🎯 Features

- **Association Rule Mining**: Uses Apriori/FP-Growth algorithms to discover product relationships
- **Smart Bundle Recommendations**: Identifies top bundles based on lift, support, and confidence
- **Dynamic Pricing**: Suggests optimal bundle prices with multiple discount strategies
- **Interactive Chat Interface**: Natural language queries for bundle insights
- **Product Search**: Find products commonly purchased together
- **Visual Analytics**: Charts and metrics for bundle performance
- **Export Functionality**: Download bundle recommendations as CSV

## 📊 Dataset

**File**: `Assignment-1_Data.csv`

The dataset contains retail transaction data with:
- ~522,065 records
- 7 columns: BillNo, Itemname, Quantity, Date, Price, CustomerID, Country
- Semicolon-delimited format with European decimal notation (comma as decimal separator)

## 🏗️ Architecture

```
hackathon/
├── Assignment-1_Data.csv          # Dataset
├── backend/                        # FastAPI Backend
│   ├── main.py                    # API endpoints
│   ├── market_basket_agent.py     # Apriori algorithm & data processing
│   ├── insight_agent.py           # Bundle analysis & ranking
│   ├── pricing_agent.py           # Bundle pricing logic
│   └── requirements.txt           # Backend dependencies
├── frontend/                       # Streamlit Frontend
│   ├── app.py                     # Chat-style dashboard
│   └── requirements.txt           # Frontend dependencies
└── README.md                       # This file
```

## 🚀 Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Quick Setup with Virtual Environment (Recommended)

**Option 1: One-Command Setup & Run**
```powershell
.\run.ps1
```
This will create a virtual environment, install all dependencies, and start both servers.

**Option 2: Step-by-Step Setup**

1. **Create virtual environment and install dependencies:**
   ```powershell
   .\setup.ps1
   ```

2. **Start the application:**
   ```powershell
   .\start_with_venv.ps1
   ```
   OR (for batch file)
   ```powershell
   start_with_venv.bat
   ```

### Manual Setup (Without Virtual Environment)

### 1. Install Backend Dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### 2. Install Frontend Dependencies

```powershell
cd ../frontend
pip install -r requirements.txt
```

### 3. Start the Backend (FastAPI)

Open a terminal in the `backend` folder:

```powershell
cd backend
python -m uvicorn main:app --reload
```

The API will be available at: `http://localhost:8000`

**API Documentation**: Navigate to `http://localhost:8000/docs` for interactive API docs

### 4. Start the Frontend (Streamlit)

Open a **new terminal** in the `frontend` folder:

```powershell
cd frontend
streamlit run app.py
```

The Streamlit app will open automatically in your browser at: `http://localhost:8501`

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/generate_rules` | POST | Run Apriori and generate association rules |
| `/top_bundles` | GET | Get top N bundle recommendations |
| `/bundle_price` | POST | Calculate bundle price with discount |
| `/search_product` | POST | Search bundles containing a product |
| `/insights` | GET | Get overall basket insights |
| `/frequent_items` | GET | Get most frequently purchased items |
| `/analyze_bundle` | POST | Analyze custom bundle potential |
| `/compare_pricing` | POST | Compare pricing strategies |
| `/stats` | GET | Get dataset statistics |

## 💬 Example Queries (Streamlit Chat)

Try these natural language queries in the chat interface:

- "Show me the top 5 bundle ideas"
- "What products are often bought with HEART"
- "Show me popular items"
- "Give me insights about the data"
- "Show me bundle recommendations"

## 🎛️ Key Components

### Backend Agents

1. **MarketBasketAgent** (`market_basket_agent.py`)
   - Loads and processes transaction data
   - Transforms data into basket format
   - Runs Apriori/FP-Growth algorithms
   - Generates association rules with support, confidence, and lift

2. **InsightAgent** (`insight_agent.py`)
   - Ranks bundles by lift and relevance
   - Searches for product-specific bundles
   - Provides category insights and statistics
   - Analyzes bundle potential

3. **PricingAgent** (`pricing_agent.py`)
   - Calculates optimal bundle prices
   - Implements multiple pricing strategies:
     - **Lift-based**: Discount based on association strength
     - **Volume-based**: Discount based on number of items
     - **Fixed**: Standard discount percentage (5-15%)
   - Estimates revenue lift and break-even analysis

### Frontend Features

- **Chat Interface**: Natural language query processing
- **Sidebar Tools**:
  - Quick actions (Top Bundles, Insights, Popular Items)
  - Bundle pricing calculator
  - CSV export functionality
- **Visual Displays**:
  - Bundle cards with metrics (support, confidence, lift)
  - Bar charts for popular items
  - Dataset statistics dashboard

## 📈 Metrics Explained

- **Support**: How frequently the bundle appears in transactions (e.g., 0.05 = 5% of all transactions)
- **Confidence**: Probability that consequent is purchased given antecedent (e.g., 0.8 = 80% confidence)
- **Lift**: How much more likely items are purchased together vs. independently
  - Lift > 1: Positive correlation (items are bought together)
  - Lift = 1: No correlation
  - Lift < 1: Negative correlation (items rarely bought together)

## 🎨 Bundle Pricing Strategies

### 1. Lift-Based Strategy
Discount varies based on association strength:
- High lift (>3): 11-15% discount
- Medium lift (2-3): 8-11% discount
- Low lift (1-2): 5-8% discount

### 2. Volume-Based Strategy
Discount based on bundle size:
- 5+ items: 12-15% discount
- 3-4 items: 8-12% discount
- 2 items: 5-8% discount

### 3. Fixed Strategy
Standard random discount between 5-15%

## 🔧 Configuration

### Adjust Apriori Parameters

Edit in `backend/main.py` or send via API:

```python
min_support = 0.01  # Minimum 1% transaction frequency
min_lift = 1.0      # Minimum lift threshold
use_fpgrowth = False  # Use FP-Growth for faster processing
```

### Adjust Frontend Settings

Edit in `frontend/app.py`:

```python
API_BASE_URL = "http://localhost:8000"  # Backend URL
```

## 📥 Export Bundles

1. Click "Export Bundles to CSV" in the sidebar
2. Choose number of bundles to export
3. Download `bundle_recommendations.csv`

The CSV includes: bundle rank, items, support, confidence, lift, total price, and insights.

## 🐛 Troubleshooting

### Backend won't start
- Ensure all dependencies are installed: `pip install -r backend/requirements.txt`
- Check if port 8000 is available
- Verify `Assignment-1_Data.csv` is in the root directory

### Frontend shows "Backend API not running"
- Make sure backend is running on port 8000
- Check terminal for backend error messages
- Verify API_BASE_URL in `frontend/app.py`

### "No bundles found"
- Lower the `min_support` parameter (try 0.005 instead of 0.01)
- Lower the `min_lift` parameter (try 1.0 instead of 1.5)
- The dataset might not have enough co-occurrences for strict thresholds

### Slow performance
- Use FP-Growth instead of Apriori: set `use_fpgrowth=True`
- Increase `min_support` to reduce number of itemsets
- Consider sampling the dataset for testing

## 📚 Technologies Used

| Component | Technology |
|-----------|-----------|
| Backend API | FastAPI |
| Server | Uvicorn |
| Frontend | Streamlit |
| Data Processing | Pandas, NumPy |
| Association Rules | mlxtend |
| Visualization | Matplotlib |
| API Requests | requests |

## 🚀 Future Enhancements

- [ ] Add caching for faster repeated queries
- [ ] Support file upload for custom datasets
- [ ] Add time-series analysis for seasonal bundles
- [ ] Implement customer segmentation
- [ ] Add A/B testing simulation
- [ ] Create dashboard with Plotly for interactive charts
- [ ] Add authentication and user management
- [ ] Deploy to cloud (AWS/Azure/GCP)

## 📝 License

This project is created for educational and demonstration purposes.

## 👥 Support

For issues or questions, please check:
1. Backend logs in the terminal running `uvicorn`
2. Frontend logs in the terminal running `streamlit`
3. API documentation at `http://localhost:8000/docs`

## 🎉 Getting Started

1. Install dependencies (backend & frontend)
2. Start backend: `cd backend && python -m uvicorn main:app --reload`
3. Start frontend: `cd frontend && streamlit run app.py`
4. Open browser to `http://localhost:8501`
5. Try example query: "Show me the top 5 bundle ideas"

**Happy bundling! 🛒✨**
# market
