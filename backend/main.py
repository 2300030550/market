"""
FastAPI Backend for SKU Bundling Opportunity Finder
Exposes endpoints for market basket analysis and bundle recommendations.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import uvicorn

from market_basket_agent import get_market_basket_agent
from insight_agent import get_insight_agent
from pricing_agent import get_pricing_agent

# Initialize FastAPI app
app = FastAPI(
    title="SKU Bundling Opportunity Finder API",
    description="Backend API for market basket analysis and bundle recommendations",
    version="1.0.0"
)

# Enable CORS for Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class BundlePriceRequest(BaseModel):
    items: List[str]
    discount_percent: Optional[float] = None
    strategy: Optional[str] = "lift_based"

class ProductSearchRequest(BaseModel):
    product_name: str
    top_n: Optional[int] = 5

class GenerateRulesRequest(BaseModel):
    min_support: Optional[float] = 0.01
    min_lift: Optional[float] = 1.0
    use_fpgrowth: Optional[bool] = False


# Global state
data_loaded = False
rules_generated = False


def initialize_data():
    """Initialize data and generate rules (background task)."""
    global data_loaded, rules_generated
    
    try:
        market_agent = get_market_basket_agent()
        
        if not data_loaded:
            print("Loading data...")
            market_agent.load_data()
            market_agent.transform_to_basket()
            market_agent.encode_baskets()
            data_loaded = True
            print("✓ Data loaded successfully")
        
        if not rules_generated:
            print("Generating association rules...")
            market_agent.run_apriori(min_support=0.01)
            market_agent.generate_rules(metric="lift", min_threshold=1.0)
            rules_generated = True
            print("✓ Rules generated successfully")
        
        return True
    
    except Exception as e:
        print(f"✗ Error initializing data: {str(e)}")
        return False


@app.on_event("startup")
async def startup_event():
    """Initialize data on startup."""
    print("🚀 Starting FastAPI backend...")
    initialize_data()
    print("✓ Backend ready!")


@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "SKU Bundling Opportunity Finder API",
        "status": "running",
        "data_loaded": data_loaded,
        "rules_generated": rules_generated
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "data_loaded": data_loaded,
        "rules_generated": rules_generated
    }


@app.post("/generate_rules")
async def generate_rules(request: GenerateRulesRequest, background_tasks: BackgroundTasks):
    """
    Generate association rules using Apriori or FP-Growth algorithm.
    
    Args:
        min_support: Minimum support threshold (default: 0.01)
        min_lift: Minimum lift threshold (default: 1.0)
        use_fpgrowth: Use FP-Growth instead of Apriori (default: False)
    
    Returns:
        Association rules with metrics
    """
    global rules_generated
    
    try:
        market_agent = get_market_basket_agent()
        
        # Ensure data is loaded
        if not data_loaded:
            initialize_data()
        
        # Run algorithm
        market_agent.run_apriori(
            min_support=request.min_support,
            use_fpgrowth=request.use_fpgrowth
        )
        
        # Generate rules
        market_agent.generate_rules(
            metric="lift",
            min_threshold=request.min_lift
        )
        
        rules_generated = True
        
        # Get rules as JSON
        rules_json = market_agent.get_rules_json()
        
        return {
            "status": "success",
            "total_rules": len(rules_json),
            "parameters": {
                "min_support": request.min_support,
                "min_lift": request.min_lift,
                "algorithm": "FP-Growth" if request.use_fpgrowth else "Apriori"
            },
            "rules": rules_json[:50]  # Return first 50 rules
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating rules: {str(e)}")


@app.get("/top_bundles")
async def get_top_bundles(n: int = 5, min_lift: float = 1.5):
    """
    Get top N bundle recommendations.
    
    Args:
        n: Number of bundles to return (default: 5)
        min_lift: Minimum lift threshold (default: 1.5)
    
    Returns:
        Top bundle recommendations with metrics
    """
    try:
        # Ensure data and rules are ready
        if not data_loaded or not rules_generated:
            initialize_data()
        
        insight_agent = get_insight_agent()
        bundles = insight_agent.get_top_bundles(n=n, min_lift=min_lift)
        
        return {
            "status": "success",
            "total_bundles": len(bundles),
            "bundles": bundles
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting bundles: {str(e)}")


@app.post("/bundle_price")
async def calculate_bundle_price(request: BundlePriceRequest):
    """
    Calculate optimal price for a bundle.
    
    Args:
        items: List of item names
        discount_percent: Optional fixed discount percentage
        strategy: Pricing strategy ('fixed', 'lift_based', 'volume_based')
    
    Returns:
        Bundle pricing details
    """
    try:
        if not request.items:
            raise HTTPException(status_code=400, detail="Items list cannot be empty")
        
        pricing_agent = get_pricing_agent()
        pricing = pricing_agent.calculate_bundle_price(
            items=request.items,
            discount_percent=request.discount_percent,
            strategy=request.strategy
        )
        
        if 'error' in pricing:
            raise HTTPException(status_code=404, detail=pricing['error'])
        
        return {
            "status": "success",
            "pricing": pricing
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating price: {str(e)}")


@app.post("/search_product")
async def search_product_bundles(request: ProductSearchRequest):
    """
    Search for bundles containing a specific product.
    
    Args:
        product_name: Name of the product to search for
        top_n: Number of results to return
    
    Returns:
        Bundles containing the product
    """
    try:
        if not data_loaded or not rules_generated:
            initialize_data()
        
        insight_agent = get_insight_agent()
        bundles = insight_agent.search_product_bundles(
            product_name=request.product_name,
            top_n=request.top_n
        )
        
        if not bundles:
            return {
                "status": "success",
                "message": f"No bundles found containing '{request.product_name}'",
                "bundles": []
            }
        
        return {
            "status": "success",
            "product": request.product_name,
            "total_bundles": len(bundles),
            "bundles": bundles
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching product: {str(e)}")


@app.get("/insights")
async def get_insights():
    """
    Get overall insights about basket patterns.
    
    Returns:
        Category insights and statistics
    """
    try:
        if not data_loaded or not rules_generated:
            initialize_data()
        
        insight_agent = get_insight_agent()
        insights = insight_agent.get_category_insights()
        
        return {
            "status": "success",
            "insights": insights
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting insights: {str(e)}")


@app.get("/frequent_items")
async def get_frequent_items(top_n: int = 10):
    """
    Get the most frequently purchased items.
    
    Args:
        top_n: Number of items to return (default: 10)
    
    Returns:
        List of frequent items with statistics
    """
    try:
        if not data_loaded:
            initialize_data()
        
        insight_agent = get_insight_agent()
        items = insight_agent.get_frequent_items(top_n=top_n)
        
        return {
            "status": "success",
            "total_items": len(items),
            "items": items
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting frequent items: {str(e)}")


@app.post("/analyze_bundle")
async def analyze_bundle(request: BundlePriceRequest):
    """
    Analyze the potential of a custom bundle.
    
    Args:
        items: List of item names
    
    Returns:
        Bundle potential analysis
    """
    try:
        if not data_loaded:
            initialize_data()
        
        insight_agent = get_insight_agent()
        analysis = insight_agent.analyze_bundle_potential(request.items)
        
        if 'error' in analysis:
            raise HTTPException(status_code=404, detail=analysis['error'])
        
        return {
            "status": "success",
            "analysis": analysis
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing bundle: {str(e)}")


@app.post("/compare_pricing")
async def compare_pricing_strategies(request: BundlePriceRequest):
    """
    Compare different pricing strategies for a bundle.
    
    Args:
        items: List of item names
    
    Returns:
        Comparison of pricing strategies
    """
    try:
        if not request.items:
            raise HTTPException(status_code=400, detail="Items list cannot be empty")
        
        pricing_agent = get_pricing_agent()
        comparison = pricing_agent.compare_pricing_strategies(request.items)
        
        return {
            "status": "success",
            "comparison": comparison
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error comparing strategies: {str(e)}")


@app.get("/stats")
async def get_statistics():
    """Get dataset statistics."""
    try:
        if not data_loaded:
            initialize_data()
        
        market_agent = get_market_basket_agent()
        
        stats = {
            "total_transactions": len(market_agent.df_basket) if market_agent.df_basket is not None else 0,
            "total_items": market_agent.df_raw['Itemname'].nunique() if market_agent.df_raw is not None else 0,
            "total_records": len(market_agent.df_raw) if market_agent.df_raw is not None else 0,
            "total_customers": market_agent.df_raw['CustomerID'].nunique() if market_agent.df_raw is not None else 0,
            "rules_generated": rules_generated,
            "total_rules": len(market_agent.rules) if market_agent.rules is not None else 0
        }
        
        return {
            "status": "success",
            "statistics": stats
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting statistics: {str(e)}")


if __name__ == "__main__":
    # Run the FastAPI server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
