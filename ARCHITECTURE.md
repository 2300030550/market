# System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     SKU BUNDLING OPPORTUNITY FINDER                      │
│                    (Market Basket Intelligence Agent)                    │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                              DATA LAYER                                  │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  📄 Assignment-1_Data.csv                                                │
│  ├── BillNo: Transaction ID                                             │
│  ├── Itemname: Product name                                             │
│  ├── Quantity: Units purchased                                          │
│  ├── Date: Transaction timestamp                                        │
│  ├── Price: Unit price                                                  │
│  ├── CustomerID: Customer ID                                            │
│  └── Country: Customer location                                         │
│                                                                          │
│  Format: Semicolon-delimited, European decimals (comma)                 │
│  Size: ~522,065 rows, 7 columns                                         │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ Data Loading
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                            BACKEND LAYER                                 │
│                          (FastAPI - Port 8000)                           │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  🧠 MARKET BASKET AGENT (market_basket_agent.py)               │    │
│  ├────────────────────────────────────────────────────────────────┤    │
│  │  • Load CSV data (handle semicolon delimiter)                  │    │
│  │  • Clean & preprocess (remove negatives, nulls)                │    │
│  │  • Transform to basket format (group by BillNo)                │    │
│  │  • One-hot encode for Apriori                                  │    │
│  │  • Run Apriori or FP-Growth algorithm                          │    │
│  │  • Generate association rules                                  │    │
│  │  • Calculate support, confidence, lift                         │    │
│  │  • Store item prices                                           │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                           │                                              │
│                           │ Rules Feed                                   │
│                           ▼                                              │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  💡 INSIGHT AGENT (insight_agent.py)                           │    │
│  ├────────────────────────────────────────────────────────────────┤    │
│  │  • Rank bundles by lift & support                              │    │
│  │  • Filter by minimum thresholds                                │    │
│  │  • Generate human-readable insights                            │    │
│  │  • Search product-specific bundles                             │    │
│  │  • Analyze bundle potential                                    │    │
│  │  • Provide category statistics                                 │    │
│  │  • Identify frequent items                                     │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                           │                                              │
│                           │ Bundle Data                                  │
│                           ▼                                              │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  💰 PRICING AGENT (pricing_agent.py)                           │    │
│  ├────────────────────────────────────────────────────────────────┤    │
│  │  • Calculate bundle prices                                     │    │
│  │  • Apply discount strategies:                                  │    │
│  │    - Lift-based (strength-dependent)                           │    │
│  │    - Volume-based (size-dependent)                             │    │
│  │    - Fixed (standard 5-15%)                                    │    │
│  │  • Estimate revenue lift                                       │    │
│  │  • Compare strategies                                          │    │
│  │  • Break-even analysis                                         │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  🚀 FASTAPI SERVER (main.py)                                   │    │
│  ├────────────────────────────────────────────────────────────────┤    │
│  │  API Endpoints:                                                │    │
│  │  • GET  /health              - Health check                    │    │
│  │  • GET  /stats               - Dataset statistics              │    │
│  │  • POST /generate_rules      - Run Apriori                     │    │
│  │  • GET  /top_bundles         - Top recommendations             │    │
│  │  • POST /bundle_price        - Calculate pricing               │    │
│  │  • POST /search_product      - Search bundles                  │    │
│  │  • GET  /insights            - Overall insights                │    │
│  │  • GET  /frequent_items      - Popular items                   │    │
│  │  • POST /analyze_bundle      - Analyze custom bundle           │    │
│  │  • POST /compare_pricing     - Compare strategies              │    │
│  │                                                                 │    │
│  │  Features:                                                      │    │
│  │  • CORS enabled for Streamlit                                  │    │
│  │  • Auto-load data on startup                                   │    │
│  │  • Request validation (Pydantic)                               │    │
│  │  • Error handling                                              │    │
│  │  • Interactive docs at /docs                                   │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ HTTP/JSON API
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           FRONTEND LAYER                                 │
│                        (Streamlit - Port 8501)                           │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  💬 CHAT INTERFACE (app.py)                                    │    │
│  ├────────────────────────────────────────────────────────────────┤    │
│  │                                                                 │    │
│  │  Main Chat:                                                     │    │
│  │  ┌──────────────────────────────────────────────────────────┐  │    │
│  │  │  User: "Show me the top 5 bundle ideas"                │  │    │
│  │  ├──────────────────────────────────────────────────────────┤  │    │
│  │  │  Assistant:                                             │  │    │
│  │  │  ✅ Found 5 bundle recommendations!                     │  │    │
│  │  │                                                          │  │    │
│  │  │  🎁 Bundle 1: (Lift: 4.52)                             │  │    │
│  │  │  Items: [Item A, Item B, Item C]                       │  │    │
│  │  │  Support: 0.0234 | Confidence: 78% | Lift: 4.52       │  │    │
│  │  │  💡 Strong association - 4.5x more likely together    │  │    │
│  │  └──────────────────────────────────────────────────────────┘  │    │
│  │                                                                 │    │
│  │  Query Types Supported:                                         │    │
│  │  • Bundle recommendations                                       │    │
│  │  • Product searches                                             │    │
│  │  • Pricing queries                                              │    │
│  │  • Insights & statistics                                        │    │
│  │  • Frequent items                                               │    │
│  │                                                                 │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  ⚙️ SIDEBAR TOOLS                                               │    │
│  ├────────────────────────────────────────────────────────────────┤    │
│  │                                                                 │    │
│  │  Quick Actions:                                                 │    │
│  │  [📦 Show Top 5 Bundles]                                        │    │
│  │  [📈 Show Insights]                                             │    │
│  │  [🏆 Show Popular Items]                                        │    │
│  │                                                                 │    │
│  │  Bundle Pricing Calculator:                                     │    │
│  │  ┌─────────────────────────────────┐                           │    │
│  │  │ Enter items (one per line):     │                           │    │
│  │  │ Item A                           │                           │    │
│  │  │ Item B                           │                           │    │
│  │  └─────────────────────────────────┘                           │    │
│  │  Strategy: [lift_based ▼]                                      │    │
│  │  [Calculate Price]                                              │    │
│  │                                                                 │    │
│  │  Export:                                                        │    │
│  │  [📥 Export Bundles to CSV]                                     │    │
│  │                                                                 │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  📊 VISUALIZATIONS                                              │    │
│  ├────────────────────────────────────────────────────────────────┤    │
│  │  • Bundle cards with metrics                                   │    │
│  │  • Bar charts for popular items                                │    │
│  │  • Statistics dashboard                                        │    │
│  │  • Real-time updates                                           │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                            USER INTERFACE                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  🌐 Web Browser (http://localhost:8501)                                 │
│  • Interactive chat                                                     │
│  • Real-time responses                                                  │
│  • Visual bundle cards                                                  │
│  • Charts & metrics                                                     │
│  • Export functionality                                                 │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘


DATA FLOW:
──────────

1. CSV → Market Basket Agent: Load & transform data
2. Market Basket Agent → Insight Agent: Association rules
3. Insight Agent → Pricing Agent: Bundle recommendations
4. All Agents → FastAPI: Expose via REST endpoints
5. FastAPI → Streamlit: JSON responses
6. Streamlit → User: Interactive chat interface


KEY ALGORITHMS:
───────────────

• Apriori: Frequent itemset mining
• FP-Growth: Faster alternative to Apriori
• Association Rules: Support, confidence, lift calculation
• TransactionEncoder: One-hot encoding for baskets


METRICS:
────────

• Support: P(A ∪ B) - Frequency of bundle in transactions
• Confidence: P(B|A) - Probability of consequent given antecedent  
• Lift: P(A ∪ B) / [P(A) × P(B)] - Association strength


PRICING FORMULAS:
─────────────────

• Bundle Price = Σ(item_prices) × (1 - discount%)
• Discount % = f(lift, volume, strategy)
• Revenue Lift = g(discount%, association_strength)
```
