"""
Insight Agent
Analyzes and ranks bundles by lift, relevance, and business value.
"""

from typing import List, Dict, Tuple
import pandas as pd
from market_basket_agent import get_market_basket_agent


class InsightAgent:
    def __init__(self):
        """Initialize the Insight Agent."""
        self.market_agent = get_market_basket_agent()
    
    def get_top_bundles(self, n: int = 5, min_lift: float = 1.5) -> List[Dict]:
        """
        Get top N bundle recommendations based on lift and support.
        
        Args:
            n: Number of top bundles to return
            min_lift: Minimum lift threshold for bundles
        
        Returns:
            List of bundle recommendations with metrics
        """
        # Ensure rules are generated
        rules = self.market_agent.rules
        if rules is None or len(rules) == 0:
            self.market_agent.generate_rules()
            rules = self.market_agent.rules
        
        # Filter by minimum lift
        filtered_rules = rules[rules['lift'] >= min_lift].copy()
        
        if len(filtered_rules) == 0:
            return []
        
        # Sort by lift first, then by support
        filtered_rules = filtered_rules.sort_values(
            ['lift', 'support'], 
            ascending=[False, False]
        )
        
        # Get top N bundles
        top_bundles = []
        for idx, (_, row) in enumerate(filtered_rules.head(n).iterrows()):
            antecedents = row['antecedents']
            consequents = row['consequents']
            
            # Create bundle name
            bundle_items = antecedents + consequents
            
            # Calculate total price
            total_price = sum([
                self.market_agent.get_item_price(item) 
                for item in bundle_items
            ])
            
            bundle = {
                'rank': idx + 1,
                'bundle_name': f"Bundle {idx + 1}",
                'items': bundle_items,
                'antecedents': antecedents,
                'consequents': consequents,
                'support': float(row['support']),
                'confidence': float(row['confidence']),
                'lift': float(row['lift']),
                'total_price': round(total_price, 2),
                'transaction_count': int(row['support'] * len(self.market_agent.df_basket)),
                'insight': self._generate_insight(row)
            }
            
            top_bundles.append(bundle)
        
        return top_bundles
    
    def _generate_insight(self, rule_row) -> str:
        """Generate human-readable insight for a rule."""
        lift = rule_row['lift']
        confidence = rule_row['confidence'] * 100
        
        if lift > 5:
            strength = "very strong"
        elif lift > 3:
            strength = "strong"
        elif lift > 2:
            strength = "moderate"
        else:
            strength = "weak"
        
        insight = (
            f"This is a {strength} association. "
            f"Customers who buy these items together are {lift:.1f}x more likely "
            f"to do so than by chance. {confidence:.1f}% confidence."
        )
        
        return insight
    
    def get_category_insights(self) -> Dict:
        """Get insights about overall basket patterns."""
        rules = self.market_agent.rules
        
        if rules is None or len(rules) == 0:
            return {}
        
        insights = {
            'total_rules': len(rules),
            'avg_lift': float(rules['lift'].mean()),
            'max_lift': float(rules['lift'].max()),
            'avg_confidence': float(rules['confidence'].mean()),
            'avg_support': float(rules['support'].mean()),
            'strong_associations': len(rules[rules['lift'] > 3]),
            'moderate_associations': len(rules[(rules['lift'] > 2) & (rules['lift'] <= 3)]),
            'weak_associations': len(rules[rules['lift'] <= 2])
        }
        
        return insights
    
    def search_product_bundles(self, product_name: str, top_n: int = 5) -> List[Dict]:
        """
        Search for bundles containing a specific product.
        
        Args:
            product_name: Name of the product to search for
            top_n: Number of results to return
        
        Returns:
            List of bundles containing the product
        """
        rules = self.market_agent.rules
        
        if rules is None or len(rules) == 0:
            self.market_agent.generate_rules()
            rules = self.market_agent.rules
        
        # Search in both antecedents and consequents (case-insensitive)
        matching_rules = []
        
        for _, row in rules.iterrows():
            items = row['antecedents'] + row['consequents']
            if any(product_name.lower() in item.lower() for item in items):
                matching_rules.append(row)
        
        if len(matching_rules) == 0:
            return []
        
        # Convert to DataFrame and sort by lift
        matching_df = pd.DataFrame(matching_rules)
        matching_df = matching_df.sort_values('lift', ascending=False).head(top_n)
        
        # Format results
        results = []
        for idx, (_, row) in enumerate(matching_df.iterrows()):
            bundle_items = row['antecedents'] + row['consequents']
            total_price = sum([
                self.market_agent.get_item_price(item) 
                for item in bundle_items
            ])
            
            results.append({
                'rank': idx + 1,
                'items': bundle_items,
                'support': float(row['support']),
                'confidence': float(row['confidence']),
                'lift': float(row['lift']),
                'total_price': round(total_price, 2),
                'insight': self._generate_insight(row)
            })
        
        return results
    
    def get_frequent_items(self, top_n: int = 10) -> List[Dict]:
        """Get the most frequently purchased items."""
        if self.market_agent.df_raw is None:
            self.market_agent.load_data()
        
        item_counts = self.market_agent.df_raw.groupby('Itemname').agg({
            'Quantity': 'sum',
            'BillNo': 'nunique',
            'Price': 'mean'
        }).reset_index()
        
        item_counts.columns = ['item', 'total_quantity', 'transaction_count', 'avg_price']
        item_counts = item_counts.sort_values('transaction_count', ascending=False).head(top_n)
        
        results = []
        for _, row in item_counts.iterrows():
            results.append({
                'item': row['item'],
                'transaction_count': int(row['transaction_count']),
                'total_quantity': int(row['total_quantity']),
                'avg_price': round(float(row['avg_price']), 2)
            })
        
        return results
    
    def analyze_bundle_potential(self, items: List[str]) -> Dict:
        """
        Analyze the potential of a custom bundle.
        
        Args:
            items: List of item names in the bundle
        
        Returns:
            Analysis of the bundle's potential
        """
        if len(items) < 2:
            return {'error': 'Bundle must contain at least 2 items'}
        
        # Check if items exist in dataset
        all_items = set(self.market_agent.df_raw['Itemname'].unique())
        valid_items = [item for item in items if item in all_items]
        
        if len(valid_items) < 2:
            return {'error': 'Not enough valid items in the dataset'}
        
        # Calculate how often these items appear together
        basket_df = self.market_agent.df_basket
        
        co_occurrence = 0
        for _, row in basket_df.iterrows():
            if all(item in row['Items'] for item in valid_items):
                co_occurrence += 1
        
        support = co_occurrence / len(basket_df) if len(basket_df) > 0 else 0
        
        # Calculate individual item frequencies
        item_frequencies = {}
        for item in valid_items:
            count = sum(1 for _, row in basket_df.iterrows() if item in row['Items'])
            item_frequencies[item] = count / len(basket_df)
        
        # Calculate total price
        total_price = sum([self.market_agent.get_item_price(item) for item in valid_items])
        
        analysis = {
            'items': valid_items,
            'support': round(support, 4),
            'co_occurrence_count': co_occurrence,
            'total_transactions': len(basket_df),
            'item_frequencies': {k: round(v, 4) for k, v in item_frequencies.items()},
            'total_price': round(total_price, 2),
            'recommendation': 'Good bundle' if support > 0.01 else 'Low co-occurrence'
        }
        
        return analysis


# Singleton instance
_insight_agent = None

def get_insight_agent() -> InsightAgent:
    """Get or create the singleton InsightAgent instance."""
    global _insight_agent
    if _insight_agent is None:
        _insight_agent = InsightAgent()
    return _insight_agent
