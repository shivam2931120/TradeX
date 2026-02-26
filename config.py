# yeh module saari constants aur configuration values rakhta hai
# koi bhi hardcoded value code ke andar nahi hogi — sab yahan se aayengi

# --- Binance Futures Testnet ka base URL ---
BASE_URL = "https://testnet.binancefuture.com"

# --- API request timeout seconds mein ---
DEFAULT_TIMEOUT = 10

# --- Futures trading ke liye valid symbols ki list (common ones) ---
# production mein yeh API se dynamically fetch ho sakti hai
VALID_SIDES = ["BUY", "SELL"]
VALID_ORDER_TYPES = ["MARKET", "LIMIT"]

# --- Order placement ke liye minimum quantity ---
MIN_QUANTITY = 0.0

# --- Log file ka relative path ---
LOG_FILE_PATH = "logs/trading.log"

# --- Console output ke liye decorative separators ---
SEPARATOR = "=" * 40
THIN_SEPARATOR = "-" * 40

# --- Success aur failure ke liye icons ---
SUCCESS_ICON = "[✓]"
FAILURE_ICON = "[✗]"
INFO_ICON    = "[i]"
