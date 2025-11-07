"""
Pricing Agent
Suggests optimal bundle prices with discount strategies.
"""

from typing import List, Dict
import random
from market_basket_agent import get_market_basket_agent


class PricingAgent:
    def __init__(self):
        """Initialize the Pricing Agent."""
        self.market_agent = get_market_basket_agent()
        self.min_discount = 5  # 5%
        self.max_discount = 15  # 15%
    
    def calculate_bundle_price(
        self, 
        items: List[str], 
        discount_percent: float = None,
        strategy: str = "lift_based"
    ) -> Dict:
        """
        Calculate optimal bundle price with discount.
        
        Args:
            items: List of item names in the bundle
            discount_percent: Fixed discount percentage (if None, will be calculated)
            strategy: Pricing strategy - 'lift_based', 'fixed', 'volume_based'
        
        Returns:
            Dictionary with pricing details
        """
        if len(items) == 0:
            return {'error': 'No items provided'}
        
        # Get individual prices
        item_prices = {}
        total_original_price = 0
        
        for item in items:
            price = self.market_agent.get_item_price(item)
            if price > 0:
                item_prices[item] = price
                total_original_price += price
        
        if total_original_price == 0:
            return {'error': 'Items not found or have no price data'}
        
        # Calculate discount based on strategy
        if discount_percent is None:
            if strategy == "lift_based":
                discount_percent = self._calculate_lift_based_discount(items)
            elif strategy == "volume_based":
                discount_percent = self._calculate_volume_based_discount(len(items))
            else:  # fixed
                discount_percent = random.uniform(self.min_discount, self.max_discount)
        
        # Ensure discount is within bounds
        discount_percent = max(self.min_discount, min(self.max_discount, discount_percent))
        
        # Calculate bundle price
        discount_amount = total_original_price * (discount_percent / 100)
        bundle_price = total_original_price - discount_amount
        savings = discount_amount
        
        # Estimate revenue lift (based on lift score if available)
        revenue_lift = self._estimate_revenue_lift(items, discount_percent)
        
        result = {
            'items': items,
            'item_prices': {k: round(v, 2) for k, v in item_prices.items()},
            'original_total': round(total_original_price, 2),
            'discount_percent': round(discount_percent, 2),
            'discount_amount': round(discount_amount, 2),
            'bundle_price': round(bundle_price, 2),
            'savings': round(savings, 2),
            'estimated_revenue_lift': revenue_lift,
            'strategy': strategy,
            'recommendation': self._generate_pricing_recommendation(
                discount_percent, 
                revenue_lift
            )
        }
        
        return result
    
    def _calculate_lift_based_discount(self, items: List[str]) -> float:
        """Calculate discount based on association lift."""
        # Try to find lift score for these items
        rules = self.market_agent.rules
        
        if rules is None or len(rules) == 0:
            return 10.0  # Default 10%
        
        # Find rules containing these items
        max_lift = 1.0
        
        for _, row in rules.iterrows():
            bundle_items = set(row['antecedents'] + row['consequents'])
            if set(items).issubset(bundle_items):
                max_lift = max(max_lift, row['lift'])
        
        # Higher lift = higher discount (more incentive)
        # Lift 1-2: 5-8%, Lift 2-3: 8-11%, Lift 3+: 11-15%
        if max_lift >= 3:
            discount = random.uniform(11, 15)
        elif max_lift >= 2:
            discount = random.uniform(8, 11)
        else:
            discount = random.uniform(5, 8)
        
        return discount
    
    def _calculate_volume_based_discount(self, num_items: int) -> float:
        """Calculate discount based on number of items in bundle."""
        # More items = higher discount
        if num_items >= 5:
            return random.uniform(12, 15)
        elif num_items >= 3:
            return random.uniform(8, 12)
        else:
            return random.uniform(5, 8)
    
    def _estimate_revenue_lift(self, items: List[str], discount: float) -> str:
        """Estimate revenue lift based on discount and association strength."""
        # This is a simplified estimation
        # In practice, would use historical data and A/B testing
        
        if discount >= 12:
            lift_range = "15-25%"
        elif discount >= 9:
            lift_range = "10-15%"
        else:
            lift_range = "5-10%"
        
        return lift_range
    
    def _generate_pricing_recommendation(
        self, 
        discount: float, 
        revenue_lift: str
    ) -> str:
        """Generate pricing recommendation text."""
        if discount >= 12:
            recommendation = (
                f"Aggressive pricing strategy with {discount:.1f}% discount. "
                f"Expected to drive strong adoption with {revenue_lift} revenue lift."
            )
        elif discount >= 9:
            recommendation = (
                f"Moderate pricing strategy with {discount:.1f}% discount. "
                f"Balanced approach with {revenue_lift} expected revenue lift."
            )
        else:
            recommendation = (
                f"Conservative pricing strategy with {discount:.1f}% discount. "
                f"Lower risk with {revenue_lift} expected revenue lift."
            )
        
        return recommendation
    
    def suggest_bundle_prices(self, bundles: List[Dict]) -> List[Dict]:
        """
        Suggest prices for multiple bundles.
        
        Args:
            bundles: List of bundle dictionaries with 'items' key
        
        Returns:
            List of bundles with pricing information
        """
        priced_bundles = []
        
        for bundle in bundles:
            items = bundle.get('items', [])
            if not items:
                continue
            
            # Use lift from bundle if available
            lift = bundle.get('lift', 1.0)
            
            # Calculate pricing
            pricing = self.calculate_bundle_price(
                items, 
                strategy="lift_based"
            )
            
            if 'error' not in pricing:
                # Merge bundle info with pricing
                priced_bundle = {**bundle, **pricing}
                priced_bundles.append(priced_bundle)
        
        return priced_bundles
    
    def compare_pricing_strategies(self, items: List[str]) -> Dict:
        """
        Compare different pricing strategies for a bundle.
        
        Args:
            items: List of item names
        
        Returns:
            Comparison of different pricing strategies
        """
        strategies = ['fixed', 'lift_based', 'volume_based']
        comparisons = {}
        
        for strategy in strategies:
            pricing = self.calculate_bundle_price(items, strategy=strategy)
            if 'error' not in pricing:
                comparisons[strategy] = {
                    'bundle_price': pricing['bundle_price'],
                    'discount_percent': pricing['discount_percent'],
                    'savings': pricing['savings'],
                    'estimated_revenue_lift': pricing['estimated_revenue_lift'],
                    'recommendation': pricing['recommendation']
                }
        
        # Add recommendation for best strategy
        if comparisons:
            best_strategy = max(
                comparisons.items(),
                key=lambda x: float(x[1]['estimated_revenue_lift'].split('-')[0].replace('%', ''))
            )
            
            comparisons['recommended_strategy'] = {
                'strategy': best_strategy[0],
                'reason': 'Highest expected revenue lift'
            }
        
        return comparisons
    
    def calculate_break_even(
        self, 
        items: List[str], 
        discount_percent: float
    ) -> Dict:
        """
        Calculate break-even point for bundle pricing.
        
        Args:
            items: List of item names
            discount_percent: Discount percentage
        
        Returns:
            Break-even analysis
        """
        pricing = self.calculate_bundle_price(items, discount_percent)
        
        if 'error' in pricing:
            return pricing
        
        # Assuming 30% profit margin on individual items
        profit_margin = 0.30
        
        original_profit = pricing['original_total'] * profit_margin
        bundle_profit = pricing['bundle_price'] * profit_margin
        profit_loss_per_bundle = original_profit - bundle_profit
        
        # Break-even: need to sell enough extra bundles to compensate
        # Assuming 20% increase in sales due to bundling
        sales_increase = 0.20
        
        analysis = {
            'items': items,
            'original_total': pricing['original_total'],
            'bundle_price': pricing['bundle_price'],
            'discount_percent': discount_percent,
            'original_profit_per_sale': round(original_profit, 2),
            'bundle_profit_per_sale': round(bundle_profit, 2),
            'profit_loss_per_bundle': round(profit_loss_per_bundle, 2),
            'required_sales_increase': f"{sales_increase * 100}%",
            'break_even_recommendation': (
                f"Need to increase bundle sales by at least {sales_increase * 100}% "
                f"to compensate for {discount_percent}% discount."
            )
        }
        
        return analysis


# Singleton instance
_pricing_agent = None

def get_pricing_agent() -> PricingAgent:
    """Get or create the singleton PricingAgent instance."""
    global _pricing_agent
    if _pricing_agent is None:
        _pricing_agent = PricingAgent()
    return _pricing_agent
