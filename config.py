"""
Configuration settings for Halot Mage 8K web scraper
"""

# Search parameters
SEARCH_TERMS = [
    "halot mage 8k pantalla",
    "halot mage 8k lcd",
    "halot mage 8k screen",
    "pantalla lcd uv halot mage 8k",
    "replacement lcd halot mage 8k"
]

# Results limit per store
RESULTS_PER_STORE = 20

# Request settings
REQUEST_TIMEOUT = 10  # seconds
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'

# Store configurations
STORES = {
    'mercado_libre': {
        'name': 'Mercado Libre',
        'url_base': 'https://listado.mercadolibre.com.mx/',
        'enabled': True,
        'timeout': 15
    },
    'amazon_mexico': {
        'name': 'Amazon México',
        'url_base': 'https://www.amazon.com.mx/s',
        'enabled': True,
        'timeout': 15
    },
    'ebay_mexico': {
        'name': 'eBay México',
        'url_base': 'https://www.ebay.com.mx/sch/i.html',
        'enabled': True,
        'timeout': 15
    },
    'steren': {
        'name': 'Steren',
        'url_base': 'https://www.steren.com.mx/buscar',
        'enabled': True,
        'timeout': 10
    },
    'elektra': {
        'name': 'Elektra',
        'url_base': 'https://www.elektra.com.mx/search',
        'enabled': True,
        'timeout': 10
    },
    'best_buy': {
        'name': 'Best Buy México',
        'url_base': 'https://www.bestbuy.com.mx/search',
        'enabled': True,
        'timeout': 10
    }
}

# Output settings
OUTPUT_FORMAT = {
    'csv': True,
    'html': True,
    'json': False,
    'console': True
}

# CSV settings
CSV_FILENAME = 'halot_mage8k_prices.csv'
CSV_ENCODING = 'utf-8'

# HTML settings
HTML_FILENAME = 'halot_mage8k_prices.html'
HTML_ENCODING = 'utf-8'
HTML_THEME = 'light'  # 'light' or 'dark'

# Price range filter (optional)
PRICE_RANGE = {
    'min': 0,      # MXN
    'max': 10000   # MXN
}

# Remove duplicates
REMOVE_DUPLICATES = True

# Logging
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FILE = 'scraper.log'

# Database (for future use)
DATABASE_ENABLED = False
DATABASE_TYPE = 'sqlite'  # sqlite, mysql, postgresql
DATABASE_FILE = 'halot_mage8k.db'

# Proxy settings (optional)
USE_PROXY = False
PROXY_LIST = [
    # 'http://proxy.example.com:8080',
]

# Notification settings (for future use)
NOTIFICATIONS_ENABLED = False
NOTIFICATION_TYPE = 'email'  # email, telegram, webhook
NOTIFICATION_PRICE_DROP = 500  # MXN - notify if price drops below this

# Email settings (for notifications)
EMAIL_SETTINGS = {
    'enabled': False,
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'your_email@gmail.com',
    'sender_password': 'your_app_password',
    'recipient_email': 'recipient@example.com'
}

# Telegram settings (for notifications)
TELEGRAM_SETTINGS = {
    'enabled': False,
    'bot_token': 'your_bot_token',
    'chat_id': 'your_chat_id'
}

# Performance settings
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds
CONCURRENT_REQUESTS = 3

# Cache settings
USE_CACHE = False
CACHE_DURATION = 3600  # seconds (1 hour)
CACHE_FILE = '.cache/scraper_cache.pkl'

# Advanced settings
HEADLESS_BROWSER = False  # Use Selenium for JavaScript-heavy sites
BROWSER_TYPE = 'chrome'  # chrome or firefox
IMPLICIT_WAIT = 10  # seconds

# Data quality settings
MIN_NAME_LENGTH = 5  # Minimum characters in product name
MIN_PRICE = 100  # Minimum price in MXN
MAX_PRICE = 10000  # Maximum price in MXN
