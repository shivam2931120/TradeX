#!/usr/bin/env python3
# yeh main CLI entry point hai — user yahan se commands deta hai
# argparse se arguments parse hote hain aur order place hota hai

import sys
import argparse
from typing import Optional

from binance.exceptions import BinanceAPIException, BinanceOrderException

from bot.client import BinanceClientWrapper
from bot.validators import validate_order_params
from bot.orders import place_market_order, place_limit_order
from bot.logging_config import logger
from config import SEPARATOR, THIN_SEPARATOR, SUCCESS_ICON, FAILURE_ICON, INFO_ICON


# ============================================================
#  Console Output Helper Functions
# ============================================================

def print_separator(thin: bool = False) -> None:
    """Console par ek decorative separator line print karta hai."""
    print(THIN_SEPARATOR if thin else SEPARATOR)


def print_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> None:
    """
    Order place karne se pehle ek clean summary print karta hai.

    Args:
        symbol: Trading pair
        side: BUY ya SELL
        order_type: MARKET ya LIMIT
        quantity: Order ki quantity
        price: LIMIT order ke liye price
    """
    print_separator()
    print("       ORDER SUMMARY       ")
    print_separator()
    print(f"  Symbol   : {symbol}")
    print(f"  Side     : {side}")
    print(f"  Type     : {order_type}")
    print(f"  Quantity : {quantity}")

    # sirf LIMIT order mein price relevant hai
    if order_type == "LIMIT" and price is not None:
        print(f"  Price    : {price}")

    print_separator(thin=True)


def print_order_response(response: dict) -> None:
    """
    API se aaye order response ko clean format mein print karta hai.

    Args:
        response: Parsed order response dictionary
    """
    print_separator()
    print("       ORDER RESPONSE      ")
    print_separator()
    print(f"  Order ID      : {response.get('order_id', 'N/A')}")
    print(f"  Status        : {response.get('status', 'N/A')}")
    print(f"  Side          : {response.get('side', 'N/A')}")
    print(f"  Type          : {response.get('type', 'N/A')}")
    print(f"  Executed Qty  : {response.get('executed_qty', '0')}")
    print(f"  Orig Qty      : {response.get('orig_qty', '0')}")

    # average price sirf tab relevant hai jab order execute ho gaya ho
    avg_price = response.get("avg_price", "0")
    if avg_price and float(avg_price) > 0:
        print(f"  Avg Price     : {avg_price}")
    else:
        # LIMIT order pending ho to requested price dikhao
        limit_price = response.get("price", "0")
        if limit_price and float(limit_price) > 0:
            print(f"  Limit Price   : {limit_price}")

    print_separator(thin=True)


def print_success(message: str) -> None:
    """Green-style success message print karta hai."""
    print(f"\n{SUCCESS_ICON} {message}\n")


def print_failure(message: str) -> None:
    """Error-style failure message print karta hai."""
    print(f"\n{FAILURE_ICON} {message}\n", file=sys.stderr)


def print_info(message: str) -> None:
    """Informational message print karta hai."""
    print(f"{INFO_ICON} {message}")


# ============================================================
#  Argument Parser Setup
# ============================================================

def build_argument_parser() -> argparse.ArgumentParser:
    """
    CLI ke liye argparse parser configure karta hai.

    Returns:
        Configured ArgumentParser object
    """
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description=(
            "Binance Futures Testnet Trading Bot — "
            "MARKET aur LIMIT orders place karne ke liye"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market Buy Order:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  Limit Sell Order:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000

  Limit Buy Order:
    python cli.py --symbol ETHUSDT --side BUY --type LIMIT --quantity 0.1 --price 2500
        """,
    )

    # --- zaroori arguments ---
    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        metavar="SYMBOL",
        help="Trading pair (jaise BTCUSDT, ETHUSDT)",
    )
    parser.add_argument(
        "--side",
        type=str,
        required=True,
        choices=["BUY", "SELL"],
        metavar="SIDE",
        help="Order direction: BUY ya SELL",
    )
    parser.add_argument(
        "--type",
        type=str,
        required=True,
        choices=["MARKET", "LIMIT"],
        dest="order_type",
        metavar="TYPE",
        help="Order type: MARKET ya LIMIT",
    )
    parser.add_argument(
        "--quantity",
        type=float,
        required=True,
        metavar="QTY",
        help="Order ki quantity (jaise 0.01)",
    )

    # --- optional arguments ---
    parser.add_argument(
        "--price",
        type=float,
        required=False,
        default=None,
        metavar="PRICE",
        help="Order ki price — LIMIT orders ke liye zaroori hai",
    )

    return parser


# ============================================================
#  Main Execution Flow
# ============================================================

def main() -> None:
    """
    CLI ka main execution flow.

    Steps:
        1. Arguments parse karo
        2. Input validate karo
        3. Order summary print karo
        4. Binance client banao
        5. Order place karo
        6. Response print karo
        7. Success ya failure message dikhao
    """
    # ---- Step 1: CLI arguments parse karo ----
    parser = build_argument_parser()
    args = parser.parse_args()

    print_separator()
    print("   BINANCE FUTURES TESTNET BOT  ")
    print_separator()

    # ---- Step 2: Input validate karo ----
    print_info("Input validate ho raha hai...")
    try:
        validated = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except (ValueError, TypeError) as val_err:
        # validation fail hui — user ko clear message do
        print_failure(f"Validation Error: {val_err}")
        logger.warning(f"Input validation failed: {val_err}")
        sys.exit(1)

    # validated values extract karo
    symbol     = validated["symbol"]
    side       = validated["side"]
    order_type = validated["order_type"]
    quantity   = validated["quantity"]
    price      = validated["price"]

    # ---- Step 3: Order summary print karo ----
    print_order_summary(symbol, side, order_type, quantity, price)

    # ---- Step 4: Binance client banao ----
    print_info("Binance Testnet se connect ho raha hai...")
    try:
        wrapper = BinanceClientWrapper()
        client  = wrapper.get_client()
    except EnvironmentError as env_err:
        # API keys missing hain
        print_failure(f"Configuration Error: {env_err}")
        logger.error(f"Environment configuration error: {env_err}")
        sys.exit(1)
    except ConnectionError as conn_err:
        # network issue
        print_failure(f"Connection Error: {conn_err}")
        logger.error(f"Connection error: {conn_err}")
        sys.exit(1)

    print_info("Binance se connected! Order place ho raha hai...")

    # ---- Step 5: Order type ke hisaab se order place karo ----
    try:
        if order_type == "MARKET":
            # market order — turant execute hoga
            response = place_market_order(
                client=client,
                symbol=symbol,
                side=side,
                quantity=quantity,
            )
        else:
            # limit order — specified price par execute hoga
            response = place_limit_order(
                client=client,
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
            )

    except BinanceOrderException as order_err:
        # order invalid hai
        print_failure(f"Order Error: {order_err.message}")
        sys.exit(1)

    except BinanceAPIException as api_err:
        # API se error aaya — code aur message dono dikhao
        code = api_err.code if api_err.code else api_err.status_code
        print_failure(f"API Error (Code {code}): {api_err.message}")
        sys.exit(1)

    except Exception as err:
        # koi aur unexpected error
        print_failure(f"Unexpected Error: {err}")
        logger.error(f"Unexpected error in main: {err}")
        sys.exit(1)

    # ---- Step 6: Response print karo ----
    print_order_response(response)

    # ---- Step 7: Final success message dikhao ----
    print_success(
        f"Order successfully placed! "
        f"(ID: {response.get('order_id')}, Status: {response.get('status')})"
    )


# ---- script directly run karne par yahan se start hoga ----
if __name__ == "__main__":
    main()
