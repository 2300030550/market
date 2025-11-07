"""
Configuration file for SKU Bundling Opportunity Finder
Adjust these parameters to tune the system behavior.
"""

# Dataset Configuration
DATASET_PATH = "../Assignment-1_Data.csv"
DATASET_DELIMITER = ";"
DATASET_DECIMAL = ","

# Apriori Algorithm Parameters
MIN_SUPPORT = 0.01  # Minimum support threshold (1% of transactions)
MIN_CONFIDENCE = 0.3  # Minimum confidence threshold (30%)
MIN_LIFT = 1.0  # Minimum lift threshold
USE_FPGROWTH = False  # Use FP-Growth instead of Apriori (faster for large datasets)

# Bundle Recommendation Parameters
DEFAULT_TOP_N_BUNDLES = 5  # Default number of top bundles to show
MIN_LIFT_FOR_BUNDLES = 1.5  # Minimum lift for bundle recommendations

# Pricing Configuration
MIN_DISCOUNT_PERCENT = 5  # Minimum discount percentage
MAX_DISCOUNT_PERCENT = 15  # Maximum discount percentage
PROFIT_MARGIN = 0.30  # Assumed profit margin (30%)

# API Configuration
API_HOST = "0.0.0.0"
API_PORT = 8000
ENABLE_CORS = True
ALLOWED_ORIGINS = ["*"]  # In production, specify frontend URL

# Frontend Configuration
STREAMLIT_API_URL = "http://localhost:8000"
DEFAULT_CHART_STYLE = "ggplot"

# Performance Configuration
CACHE_ENABLED = True
CACHE_TTL = 3600  # Cache time-to-live in seconds (1 hour)
MAX_RESULTS_PER_QUERY = 50

# Logging Configuration
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
ENABLE_VERBOSE_LOGGING = True
