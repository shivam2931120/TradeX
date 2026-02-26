# yeh module saari input validations handle karta hai
# galat input aane par clear aur helpful error messages deta hai

from typing import Optional

from config import VALID_SIDES, VALID_ORDER_TYPES, MIN_QUANTITY


def validate_symbol(symbol: str) -> str:
    """
    Trading symbol validate karta hai.

    Args:
        symbol: Trading pair jaise BTCUSDT, ETHUSDT

    Returns:
        Uppercase mein clean symbol string

    Raises:
        ValueError: Agar symbol empty ya invalid ho
    """
    # symbol empty nahi hona chahiye
    if not symbol or not isinstance(symbol, str):
        raise ValueError("Symbol empty nahi ho sakta. Example: BTCUSDT")

    # symbol ke aage-peeche spaces hata do
    cleaned = symbol.strip().upper()

    # symbol sirf letters aur numbers se bana hona chahiye
    if not cleaned.isalnum():
        raise ValueError(
            f"Symbol '{cleaned}' invalid hai. Sirf letters aur numbers allowed hain. "
            "Example: BTCUSDT, ETHUSDT"
        )

    # symbol bahut chota nahi hona chahiye
    if len(cleaned) < 5:
        raise ValueError(
            f"Symbol '{cleaned}' bahut chota lag raha hai. "
            "Valid example: BTCUSDT"
        )

    return cleaned


def validate_side(side: str) -> str:
    """
    Order side validate karta hai — sirf BUY ya SELL allowed hai.

    Args:
        side: Order direction string

    Returns:
        Uppercase validated side string

    Raises:
        ValueError: Agar side BUY ya SELL nahi hai
    """
    # side empty nahi hona chahiye
    if not side or not isinstance(side, str):
        raise ValueError("Side empty nahi ho sakta. BUY ya SELL dena zaroori hai.")

    cleaned = side.strip().upper()

    # sirf BUY aur SELL valid hain
    if cleaned not in VALID_SIDES:
        raise ValueError(
            f"Side '{cleaned}' invalid hai. "
            f"Sirf yeh allowed hain: {', '.join(VALID_SIDES)}"
        )

    return cleaned


def validate_order_type(order_type: str) -> str:
    """
    Order type validate karta hai — sirf MARKET ya LIMIT allowed hai.

    Args:
        order_type: Order ka type

    Returns:
        Uppercase validated order type string

    Raises:
        ValueError: Agar order type invalid ho
    """
    # order type empty nahi hona chahiye
    if not order_type or not isinstance(order_type, str):
        raise ValueError(
            "Order type empty nahi ho sakta. MARKET ya LIMIT dena zaroori hai."
        )

    cleaned = order_type.strip().upper()

    # sirf MARKET aur LIMIT valid hain
    if cleaned not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Order type '{cleaned}' invalid hai. "
            f"Sirf yeh allowed hain: {', '.join(VALID_ORDER_TYPES)}"
        )

    return cleaned


def validate_quantity(quantity: float) -> float:
    """
    Order quantity validate karta hai — zero ya negative nahi honi chahiye.

    Args:
        quantity: Order ki quantity

    Returns:
        Validated float quantity

    Raises:
        ValueError: Agar quantity zero ya negative ho
        TypeError: Agar quantity number nahi ho
    """
    # quantity number hona chahiye
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        raise TypeError(
            f"Quantity ek valid number hona chahiye. Mila: '{quantity}'"
        )

    # quantity zero ya negative nahi honi chahiye
    if qty <= MIN_QUANTITY:
        raise ValueError(
            f"Quantity '{qty}' invalid hai. Zero se zyada hona zaroori hai. "
            "Example: 0.01"
        )

    return qty


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    LIMIT order ke liye price validate karta hai.

    Args:
        price: Order ki price (LIMIT ke liye zaroori)
        order_type: Order ka type (MARKET ya LIMIT)

    Returns:
        Validated float price ya None agar MARKET order hai

    Raises:
        ValueError: Agar LIMIT order mein price missing ya invalid ho
    """
    order_type_clean = order_type.strip().upper()

    # MARKET order mein price ki zaroorat nahi
    if order_type_clean == "MARKET":
        return None

    # LIMIT order mein price zaroor dena chahiye
    if price is None:
        raise ValueError(
            "LIMIT order ke liye --price argument zaroori hai. "
            "Example: --price 60000"
        )

    # price number hona chahiye
    try:
        p = float(price)
    except (TypeError, ValueError):
        raise TypeError(
            f"Price ek valid number hona chahiye. Mila: '{price}'"
        )

    # price zero ya negative nahi honi chahiye
    if p <= 0:
        raise ValueError(
            f"Price '{p}' invalid hai. Zero se zyada hona zaroori hai."
        )

    return p


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """
    Ek hi baar mein saare order parameters validate karta hai.

    Args:
        symbol: Trading pair
        side: BUY ya SELL
        order_type: MARKET ya LIMIT
        quantity: Order ki quantity
        price: Order ki price (LIMIT ke liye)

    Returns:
        Clean validated parameters ka dictionary

    Raises:
        ValueError: Koi bhi parameter galat hone par
    """
    # ek ek karke sab validate karo
    clean_symbol   = validate_symbol(symbol)
    clean_side     = validate_side(side)
    clean_type     = validate_order_type(order_type)
    clean_quantity = validate_quantity(quantity)
    clean_price    = validate_price(price, clean_type)

    # saare clean values ek dictionary mein return karo
    return {
        "symbol":     clean_symbol,
        "side":       clean_side,
        "order_type": clean_type,
        "quantity":   clean_quantity,
        "price":      clean_price,
    }
