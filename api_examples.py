"""
API Usage Examples
Demonstrates how to interact with the FastAPI backend.
"""

import requests
import json

# API Base URL
BASE_URL = "http://localhost:8000"


def print_response(title, response):
    """Pretty print API response."""
    print("\n" + "="*60)
    print(f"📌 {title}")
    print("="*60)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=2, default=str))
        print("✅ Success")
    else:
        print(f"❌ Error: {response.text}")


def example_health_check():
    """Check API health."""
    response = requests.get(f"{BASE_URL}/health")
    print_response("Health Check", response)


def example_get_statistics():
    """Get dataset statistics."""
    response = requests.get(f"{BASE_URL}/stats")
    print_response("Dataset Statistics", response)


def example_generate_rules():
    """Generate association rules."""
    payload = {
        "min_support": 0.01,
        "min_lift": 1.5,
        "use_fpgrowth": False
    }
    response = requests.post(f"{BASE_URL}/generate_rules", json=payload)
    print_response("Generate Association Rules", response)


def example_top_bundles():
    """Get top bundle recommendations."""
    params = {
        "n": 5,
        "min_lift": 1.5
    }
    response = requests.get(f"{BASE_URL}/top_bundles", params=params)
    print_response("Top 5 Bundle Recommendations", response)


def example_search_product():
    """Search for bundles containing a product."""
    payload = {
        "product_name": "HEART",
        "top_n": 5
    }
    response = requests.post(f"{BASE_URL}/search_product", json=payload)
    print_response("Search Product - HEART", response)


def example_calculate_bundle_price():
    """Calculate bundle price."""
    payload = {
        "items": [
            "WHITE HANGING HEART T-LIGHT HOLDER",
            "WHITE METAL LANTERN"
        ],
        "strategy": "lift_based"
    }
    response = requests.post(f"{BASE_URL}/bundle_price", json=payload)
    print_response("Calculate Bundle Price", response)


def example_get_insights():
    """Get overall insights."""
    response = requests.get(f"{BASE_URL}/insights")
    print_response("Overall Insights", response)


def example_frequent_items():
    """Get frequent items."""
    params = {"top_n": 10}
    response = requests.get(f"{BASE_URL}/frequent_items", params=params)
    print_response("Top 10 Frequent Items", response)


def example_analyze_bundle():
    """Analyze custom bundle."""
    payload = {
        "items": [
            "WHITE HANGING HEART T-LIGHT HOLDER",
            "WHITE METAL LANTERN",
            "CREAM CUPID HEARTS COAT HANGER"
        ]
    }
    response = requests.post(f"{BASE_URL}/analyze_bundle", json=payload)
    print_response("Analyze Custom Bundle", response)


def example_compare_pricing():
    """Compare pricing strategies."""
    payload = {
        "items": [
            "WHITE HANGING HEART T-LIGHT HOLDER",
            "WHITE METAL LANTERN"
        ]
    }
    response = requests.post(f"{BASE_URL}/compare_pricing", json=payload)
    print_response("Compare Pricing Strategies", response)


def run_all_examples():
    """Run all API examples."""
    print("\n" + "🚀 " * 20)
    print("API USAGE EXAMPLES")
    print("🚀 " * 20)
    
    print("\nMake sure the FastAPI backend is running at http://localhost:8000")
    print("Start it with: cd backend && python -m uvicorn main:app --reload")
    
    input("\nPress Enter to start examples...")
    
    # Run examples in sequence
    try:
        example_health_check()
        input("\nPress Enter for next example...")
        
        example_get_statistics()
        input("\nPress Enter for next example...")
        
        example_generate_rules()
        input("\nPress Enter for next example...")
        
        example_top_bundles()
        input("\nPress Enter for next example...")
        
        example_frequent_items()
        input("\nPress Enter for next example...")
        
        example_get_insights()
        input("\nPress Enter for next example...")
        
        example_search_product()
        input("\nPress Enter for next example...")
        
        example_calculate_bundle_price()
        input("\nPress Enter for next example...")
        
        example_analyze_bundle()
        input("\nPress Enter for next example...")
        
        example_compare_pricing()
        
        print("\n" + "="*60)
        print("✅ ALL EXAMPLES COMPLETED!")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to backend API")
        print("Make sure the FastAPI server is running:")
        print("  cd backend && python -m uvicorn main:app --reload")
    except KeyboardInterrupt:
        print("\n\n⚠️ Examples interrupted by user")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")


if __name__ == "__main__":
    run_all_examples()
