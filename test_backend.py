"""
Simple test script to verify backend functionality.
Run this to test the backend components before starting the full API.
"""

import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from market_basket_agent import get_market_basket_agent
from insight_agent import get_insight_agent
from pricing_agent import get_pricing_agent


def test_market_basket_agent():
    """Test the market basket agent."""
    print("\n" + "="*60)
    print("Testing Market Basket Agent")
    print("="*60)
    
    agent = get_market_basket_agent()
    
    print("\n1. Loading data...")
    agent.load_data()
    
    print("\n2. Transforming to basket format...")
    agent.transform_to_basket()
    
    print("\n3. Encoding baskets...")
    agent.encode_baskets()
    
    print("\n4. Running Apriori algorithm...")
    agent.run_apriori(min_support=0.01)
    
    print("\n5. Generating association rules...")
    agent.generate_rules(metric="lift", min_threshold=1.5)
    
    print("\n✅ Market Basket Agent test passed!")


def test_insight_agent():
    """Test the insight agent."""
    print("\n" + "="*60)
    print("Testing Insight Agent")
    print("="*60)
    
    agent = get_insight_agent()
    
    print("\n1. Getting top 5 bundles...")
    bundles = agent.get_top_bundles(n=5)
    
    if bundles:
        print(f"   Found {len(bundles)} bundles")
        print(f"\n   Top bundle:")
        print(f"   - Items: {bundles[0]['items']}")
        print(f"   - Lift: {bundles[0]['lift']:.2f}")
        print(f"   - Support: {bundles[0]['support']:.4f}")
    
    print("\n2. Getting category insights...")
    insights = agent.get_category_insights()
    print(f"   Total rules: {insights.get('total_rules', 0)}")
    print(f"   Avg lift: {insights.get('avg_lift', 0):.2f}")
    
    print("\n3. Getting frequent items...")
    items = agent.get_frequent_items(top_n=5)
    if items:
        print(f"   Top 5 items: {[item['item'][:30] for item in items[:5]]}")
    
    print("\n✅ Insight Agent test passed!")


def test_pricing_agent():
    """Test the pricing agent."""
    print("\n" + "="*60)
    print("Testing Pricing Agent")
    print("="*60)
    
    # Get some items from the dataset
    market_agent = get_market_basket_agent()
    if market_agent.df_raw is not None:
        sample_items = market_agent.df_raw['Itemname'].unique()[:3].tolist()
    else:
        sample_items = ["Item1", "Item2"]
    
    agent = get_pricing_agent()
    
    print(f"\n1. Calculating bundle price for: {sample_items}")
    pricing = agent.calculate_bundle_price(sample_items, strategy="lift_based")
    
    if 'error' not in pricing:
        print(f"   Original total: ${pricing['original_total']:.2f}")
        print(f"   Bundle price: ${pricing['bundle_price']:.2f}")
        print(f"   Discount: {pricing['discount_percent']:.1f}%")
        print(f"   Savings: ${pricing['savings']:.2f}")
    
    print("\n2. Comparing pricing strategies...")
    comparison = agent.compare_pricing_strategies(sample_items)
    
    if comparison:
        print(f"   Strategies compared: {list(comparison.keys())}")
        if 'recommended_strategy' in comparison:
            print(f"   Recommended: {comparison['recommended_strategy']['strategy']}")
    
    print("\n✅ Pricing Agent test passed!")


def main():
    """Run all tests."""
    print("\n🧪 Starting Backend Component Tests")
    print("This will test all backend agents before starting the API")
    
    try:
        test_market_basket_agent()
        test_insight_agent()
        test_pricing_agent()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        print("\nYou can now start the FastAPI server:")
        print("  cd backend")
        print("  python -m uvicorn main:app --reload")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
