"""
Streamlit Frontend for SKU Bundling Opportunity Finder
Interactive chat-style dashboard for exploring bundle insights.
"""

import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
import json
from typing import List, Dict
import time

# Backend API configuration
API_BASE_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="SKU Bundling Opportunity Finder",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for chat-style interface
st.markdown("""
<style>
    .chat-message {
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 5px solid #2196F3;
    }
    .bot-message {
        background-color: #f5f5f5;
        border-left: 5px solid #4CAF50;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
    .bundle-card {
        background-color: #fff3e0;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff9800;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# Helper functions
def check_backend_health():
    """Check if backend API is running."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def get_top_bundles(n=5, min_lift=1.5):
    """Fetch top bundles from API."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/top_bundles",
            params={"n": n, "min_lift": min_lift},
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching bundles: {str(e)}")
        return None


def search_product(product_name, top_n=5):
    """Search for bundles containing a product."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/search_product",
            json={"product_name": product_name, "top_n": top_n},
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error searching product: {str(e)}")
        return None


def calculate_bundle_price(items, strategy="lift_based"):
    """Calculate bundle price."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/bundle_price",
            json={"items": items, "strategy": strategy},
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error calculating price: {str(e)}")
        return None


def get_insights():
    """Get overall insights."""
    try:
        response = requests.get(f"{API_BASE_URL}/insights", timeout=30)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching insights: {str(e)}")
        return None


def get_frequent_items(top_n=10):
    """Get frequent items."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/frequent_items",
            params={"top_n": top_n},
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching frequent items: {str(e)}")
        return None


def get_statistics():
    """Get dataset statistics."""
    try:
        response = requests.get(f"{API_BASE_URL}/stats", timeout=30)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching statistics: {str(e)}")
        return None


def display_bundle_card(bundle, index):
    """Display a bundle in a card format."""
    with st.expander(f"🎁 Bundle {index + 1}: {bundle.get('bundle_name', 'Bundle')} (Lift: {bundle.get('lift', 0):.2f})", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**📦 Items in Bundle:**")
            for item in bundle.get('items', []):
                st.markdown(f"- {item}")
        
        with col2:
            st.metric("💰 Total Price", f"${bundle.get('total_price', 0):.2f}")
            st.metric("📊 Support", f"{bundle.get('support', 0):.4f}")
            st.metric("🎯 Confidence", f"{bundle.get('confidence', 0):.2%}")
            st.metric("🚀 Lift", f"{bundle.get('lift', 0):.2f}")
        
        st.markdown("**💡 Insight:**")
        st.info(bundle.get('insight', 'No insight available'))


def process_chat_query(query):
    """Process user query and return appropriate response."""
    query_lower = query.lower()
    
    # Check for bundle recommendations
    if any(word in query_lower for word in ['bundle', 'top', 'recommend', 'suggest']):
        # Extract number if mentioned
        n = 5
        for word in query.split():
            if word.isdigit():
                n = int(word)
                break
        
        with st.spinner("🔍 Finding top bundles..."):
            result = get_top_bundles(n=min(n, 10))
        
        if result and result.get('bundles'):
            st.success(f"✅ Found {len(result['bundles'])} bundle recommendations!")
            
            for idx, bundle in enumerate(result['bundles']):
                display_bundle_card(bundle, idx)
            
            return True
        else:
            st.warning("No bundles found. Try adjusting the parameters.")
            return False
    
    # Check for product search
    elif any(word in query_lower for word in ['product', 'item', 'bought with', 'often', 'commonly']):
        # Try to extract product name
        keywords = ['product', 'item', 'with', 'often', 'commonly', 'bought', 'purchased']
        words = query.split()
        product_words = [w for w in words if w.lower() not in keywords and len(w) > 2]
        
        if product_words:
            product_name = ' '.join(product_words)
            
            with st.spinner(f"🔍 Searching for bundles with '{product_name}'..."):
                result = search_product(product_name)
            
            if result and result.get('bundles'):
                st.success(f"✅ Found {len(result['bundles'])} bundles containing similar items!")
                
                for idx, bundle in enumerate(result['bundles']):
                    display_bundle_card(bundle, idx)
                
                return True
            else:
                st.warning(f"No bundles found for '{product_name}'. Try a different product name.")
                return False
        else:
            st.warning("Please specify a product name in your query.")
            return False
    
    # Check for pricing query
    elif any(word in query_lower for word in ['price', 'cost', 'discount', 'pricing']):
        st.info("💡 To calculate bundle pricing, please use the **Bundle Pricing** section in the sidebar.")
        return True
    
    # Check for insights/statistics
    elif any(word in query_lower for word in ['insight', 'statistic', 'overview', 'summary']):
        with st.spinner("📊 Fetching insights..."):
            insights_result = get_insights()
            stats_result = get_statistics()
        
        if insights_result:
            st.success("✅ Here are the insights:")
            
            insights = insights_result.get('insights', {})
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Rules", insights.get('total_rules', 0))
                st.metric("Avg Lift", f"{insights.get('avg_lift', 0):.2f}")
            with col2:
                st.metric("Strong Associations", insights.get('strong_associations', 0))
                st.metric("Max Lift", f"{insights.get('max_lift', 0):.2f}")
            with col3:
                st.metric("Avg Confidence", f"{insights.get('avg_confidence', 0):.2%}")
                st.metric("Avg Support", f"{insights.get('avg_support', 0):.4f}")
        
        if stats_result:
            stats = stats_result.get('statistics', {})
            
            st.markdown("### 📈 Dataset Statistics")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Transactions", stats.get('total_transactions', 0))
            with col2:
                st.metric("Unique Items", stats.get('total_items', 0))
            with col3:
                st.metric("Total Records", stats.get('total_records', 0))
            with col4:
                st.metric("Customers", stats.get('total_customers', 0))
        
        return True
    
    # Check for frequent items
    elif any(word in query_lower for word in ['frequent', 'popular', 'most bought', 'top items']):
        with st.spinner("🔍 Finding frequent items..."):
            result = get_frequent_items(top_n=10)
        
        if result and result.get('items'):
            st.success(f"✅ Top {len(result['items'])} most popular items:")
            
            df = pd.DataFrame(result['items'])
            st.dataframe(df, use_container_width=True)
            
            # Create bar chart
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.barh(df['item'][:10], df['transaction_count'][:10], color='skyblue')
            ax.set_xlabel('Transaction Count')
            ax.set_title('Top 10 Most Frequent Items')
            plt.tight_layout()
            st.pyplot(fig)
            
            return True
        else:
            st.warning("Unable to fetch frequent items.")
            return False
    
    else:
        st.warning("🤖 Sorry, I can only assist with bundle insights. Try asking about:\n"
                  "- Top bundle recommendations\n"
                  "- Products often bought together\n"
                  "- Bundle pricing\n"
                  "- Dataset insights and statistics\n"
                  "- Popular/frequent items")
        return False


# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Main app
def main():
    st.title("🛒 SKU Bundling Opportunity Finder")
    st.markdown("### Market Basket Intelligence Agent")
    
    # Check backend status
    backend_status = check_backend_health()
    
    if not backend_status:
        st.error("⚠️ Backend API is not running. Please start the FastAPI server on port 8000.")
        st.code("cd backend && python -m uvicorn main:app --reload", language="bash")
        return
    
    st.success("✅ Connected to backend API")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Options")
        
        # Dataset info
        with st.expander("📊 Dataset Info", expanded=False):
            stats = get_statistics()
            if stats and stats.get('statistics'):
                st.json(stats['statistics'])
        
        st.markdown("---")
        
        # Quick actions
        st.header("🚀 Quick Actions")
        
        if st.button("📦 Show Top 5 Bundles", use_container_width=True):
            st.session_state.quick_action = "top_bundles"
        
        if st.button("📈 Show Insights", use_container_width=True):
            st.session_state.quick_action = "insights"
        
        if st.button("🏆 Show Popular Items", use_container_width=True):
            st.session_state.quick_action = "frequent_items"
        
        st.markdown("---")
        
        # Bundle Pricing Tool
        st.header("💰 Bundle Pricing")
        
        items_input = st.text_area(
            "Enter items (one per line):",
            height=100,
            placeholder="WHITE HANGING HEART T-LIGHT HOLDER\nWHITE METAL LANTERN"
        )
        
        strategy = st.selectbox(
            "Pricing Strategy:",
            ["lift_based", "volume_based", "fixed"]
        )
        
        if st.button("Calculate Price", use_container_width=True):
            if items_input:
                items = [item.strip() for item in items_input.split('\n') if item.strip()]
                with st.spinner("💰 Calculating price..."):
                    result = calculate_bundle_price(items, strategy)
                
                if result and result.get('pricing'):
                    pricing = result['pricing']
                    
                    st.success("✅ Bundle Price Calculated!")
                    st.metric("Original Total", f"${pricing['original_total']:.2f}")
                    st.metric("Bundle Price", f"${pricing['bundle_price']:.2f}", 
                             f"-${pricing['savings']:.2f}")
                    st.metric("Discount", f"{pricing['discount_percent']:.1f}%")
                    st.info(pricing['recommendation'])
            else:
                st.warning("Please enter at least 2 items.")
        
        st.markdown("---")
        
        # Export option
        st.header("📥 Export")
        if st.button("Export Bundles to CSV", use_container_width=True):
            result = get_top_bundles(n=20)
            if result and result.get('bundles'):
                df = pd.DataFrame(result['bundles'])
                csv = df.to_csv(index=False)
                st.download_button(
                    "Download CSV",
                    csv,
                    "bundle_recommendations.csv",
                    "text/csv",
                    use_container_width=True
                )
    
    # Main chat interface
    st.markdown("---")
    st.header("💬 Chat Assistant")
    
    # Example queries
    with st.expander("💡 Example Queries", expanded=False):
        st.markdown("""
        - "Show me the top 5 bundle ideas"
        - "What products are often bought with HEART"
        - "Show me popular items"
        - "Give me insights about the data"
        - "Show me bundle recommendations"
        """)
        
        if st.button("Try: Show top 5 bundles"):
            st.session_state.example_query = "Show me the top 5 bundle ideas"
    
    # Chat input
    user_query = st.text_input(
        "Ask me about bundle opportunities:",
        placeholder="e.g., Show me the top 5 bundle ideas",
        key="chat_input",
        value=st.session_state.get('example_query', '')
    )
    
    if 'example_query' in st.session_state:
        del st.session_state.example_query
    
    # Process query
    if user_query:
        # Add to history
        st.session_state.chat_history.append({
            'type': 'user',
            'message': user_query,
            'timestamp': time.time()
        })
        
        # Display user message
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>You:</strong><br>
            {user_query}
        </div>
        """, unsafe_allow_html=True)
        
        # Process and display response
        with st.container():
            st.markdown("""
            <div class="chat-message bot-message">
                <strong>Assistant:</strong><br>
            """, unsafe_allow_html=True)
            
            process_chat_query(user_query)
            
            st.markdown("</div>", unsafe_allow_html=True)
    
    # Handle quick actions
    if 'quick_action' in st.session_state:
        action = st.session_state.quick_action
        del st.session_state.quick_action
        
        if action == "top_bundles":
            process_chat_query("Show me the top 5 bundles")
        elif action == "insights":
            process_chat_query("Show me insights")
        elif action == "frequent_items":
            process_chat_query("Show me popular items")
    
    # Display chat history at bottom
    if st.session_state.chat_history:
        with st.expander("📜 Chat History", expanded=False):
            for msg in reversed(st.session_state.chat_history[-10:]):
                st.markdown(f"**{msg['type'].title()}:** {msg['message']}")


if __name__ == "__main__":
    main()
