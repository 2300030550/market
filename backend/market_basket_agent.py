"""
Market Basket Agent
Handles data loading, transformation, and association rule mining using Apriori algorithm.
"""

import pandas as pd
import numpy as np
from mlxtend.frequent_patterns import apriori, association_rules, fpgrowth
from mlxtend.preprocessing import TransactionEncoder
import os
from typing import List, Dict, Tuple
import warnings
warnings.filterwarnings('ignore')


class MarketBasketAgent:
    def __init__(self, data_path: str = "../Assignment-1_Data.csv"):
        """Initialize the Market Basket Agent with dataset path."""
        self.data_path = data_path
        self.df_raw = None
        self.df_basket = None
        self.basket_encoded = None
        self.frequent_itemsets = None
        self.rules = None
        self.item_prices = {}
        
    def load_data(self) -> pd.DataFrame:
        """Load the dataset from CSV file."""
        try:
            # Read CSV with semicolon delimiter
            self.df_raw = pd.read_csv(
                self.data_path, 
                sep=';',
                encoding='utf-8',
                decimal=','  # European decimal format
            )
            
            # Clean column names
            self.df_raw.columns = self.df_raw.columns.str.strip()
            
            # Convert data types
            self.df_raw['BillNo'] = self.df_raw['BillNo'].astype(str)
            self.df_raw['CustomerID'] = self.df_raw['CustomerID'].astype(str)
            self.df_raw['Itemname'] = self.df_raw['Itemname'].astype(str).str.strip()
            
            # Clean data: remove negative quantities and missing values
            self.df_raw = self.df_raw[
                (self.df_raw['Quantity'] > 0) & 
                (self.df_raw['Price'] > 0) &
                (self.df_raw['Itemname'].notna()) &
                (self.df_raw['BillNo'].notna())
            ]
            
            # Store average prices for each item
            self._calculate_item_prices()
            
            print(f"✓ Data loaded successfully: {len(self.df_raw)} rows")
            print(f"✓ Unique transactions: {self.df_raw['BillNo'].nunique()}")
            print(f"✓ Unique items: {self.df_raw['Itemname'].nunique()}")
            
            return self.df_raw
            
        except Exception as e:
            print(f"✗ Error loading data: {str(e)}")
            raise
    
    def _calculate_item_prices(self):
        """Calculate average price for each item."""
        self.item_prices = self.df_raw.groupby('Itemname')['Price'].mean().to_dict()
    
    def transform_to_basket(self) -> pd.DataFrame:
        """Transform data into basket format (one row per transaction)."""
        if self.df_raw is None:
            self.load_data()
        
        try:
            # Group items by BillNo into lists
            basket_data = self.df_raw.groupby('BillNo')['Itemname'].apply(list).reset_index()
            basket_data.columns = ['BillNo', 'Items']
            
            self.df_basket = basket_data
            
            print(f"✓ Basket transformation complete: {len(self.df_basket)} transactions")
            
            return self.df_basket
            
        except Exception as e:
            print(f"✗ Error transforming to basket: {str(e)}")
            raise
    
    def encode_baskets(self) -> pd.DataFrame:
        """Encode baskets for Apriori algorithm (one-hot encoding)."""
        if self.df_basket is None:
            self.transform_to_basket()
        
        try:
            # Get list of transactions
            transactions = self.df_basket['Items'].tolist()
            
            # Use TransactionEncoder from mlxtend
            te = TransactionEncoder()
            te_ary = te.fit(transactions).transform(transactions)
            self.basket_encoded = pd.DataFrame(te_ary, columns=te.columns_)
            
            print(f"✓ Basket encoding complete: {self.basket_encoded.shape[0]} transactions, {self.basket_encoded.shape[1]} items")
            
            return self.basket_encoded
            
        except Exception as e:
            print(f"✗ Error encoding baskets: {str(e)}")
            raise
    
    def run_apriori(self, min_support: float = 0.01, use_fpgrowth: bool = False) -> pd.DataFrame:
        """
        Run Apriori or FP-Growth algorithm to find frequent itemsets.
        
        Args:
            min_support: Minimum support threshold (default: 0.01 = 1%)
            use_fpgrowth: Use FP-Growth instead of Apriori (faster for large datasets)
        
        Returns:
            DataFrame with frequent itemsets
        """
        if self.basket_encoded is None:
            self.encode_baskets()
        
        try:
            if use_fpgrowth:
                print(f"Running FP-Growth with min_support={min_support}...")
                self.frequent_itemsets = fpgrowth(
                    self.basket_encoded, 
                    min_support=min_support, 
                    use_colnames=True
                )
            else:
                print(f"Running Apriori with min_support={min_support}...")
                self.frequent_itemsets = apriori(
                    self.basket_encoded, 
                    min_support=min_support, 
                    use_colnames=True
                )
            
            print(f"✓ Found {len(self.frequent_itemsets)} frequent itemsets")
            
            return self.frequent_itemsets
            
        except Exception as e:
            print(f"✗ Error running algorithm: {str(e)}")
            raise
    
    def generate_rules(self, metric: str = "lift", min_threshold: float = 1.0) -> pd.DataFrame:
        """
        Generate association rules from frequent itemsets.
        
        Args:
            metric: Metric to use for filtering rules (lift, confidence, support)
            min_threshold: Minimum threshold for the metric
        
        Returns:
            DataFrame with association rules
        """
        if self.frequent_itemsets is None or len(self.frequent_itemsets) == 0:
            self.run_apriori()
        
        try:
            self.rules = association_rules(
                self.frequent_itemsets, 
                metric=metric,
                min_threshold=min_threshold
            )
            
            # Convert frozensets to lists for JSON serialization
            self.rules['antecedents'] = self.rules['antecedents'].apply(lambda x: list(x))
            self.rules['consequents'] = self.rules['consequents'].apply(lambda x: list(x))
            
            # Sort by lift descending
            self.rules = self.rules.sort_values('lift', ascending=False)
            
            print(f"✓ Generated {len(self.rules)} association rules")
            
            return self.rules
            
        except Exception as e:
            print(f"✗ Error generating rules: {str(e)}")
            raise
    
    def get_rules_json(self) -> List[Dict]:
        """Convert rules to JSON-serializable format."""
        if self.rules is None or len(self.rules) == 0:
            self.generate_rules()
        
        rules_list = []
        for _, row in self.rules.iterrows():
            rules_list.append({
                'antecedents': row['antecedents'],
                'consequents': row['consequents'],
                'support': float(row['support']),
                'confidence': float(row['confidence']),
                'lift': float(row['lift']),
                'antecedent_support': float(row['antecedent support']),
                'consequent_support': float(row['consequent support'])
            })
        
        return rules_list
    
    def get_item_price(self, item_name: str) -> float:
        """Get average price for an item."""
        return self.item_prices.get(item_name, 0.0)
    
    def find_related_products(self, product_name: str, top_n: int = 5) -> List[Dict]:
        """Find products commonly purchased with a given product."""
        if self.rules is None or len(self.rules) == 0:
            self.generate_rules()
        
        related = []
        
        # Find rules where the product is in antecedents
        for _, row in self.rules.iterrows():
            if product_name in row['antecedents']:
                for consequent in row['consequents']:
                    related.append({
                        'product': consequent,
                        'confidence': float(row['confidence']),
                        'lift': float(row['lift']),
                        'support': float(row['support'])
                    })
        
        # Sort by lift and return top N
        related = sorted(related, key=lambda x: x['lift'], reverse=True)[:top_n]
        
        return related


# Singleton instance
_market_basket_agent = None

def get_market_basket_agent(data_path: str = "../Assignment-1_Data.csv") -> MarketBasketAgent:
    """Get or create the singleton MarketBasketAgent instance."""
    global _market_basket_agent
    if _market_basket_agent is None:
        _market_basket_agent = MarketBasketAgent(data_path)
    return _market_basket_agent
