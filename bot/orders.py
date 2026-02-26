# yeh module actual order placement handle karta hai
# market aur limit dono tarah ke orders place karne ki functionality hai

from typing import Optional, Dict, Any

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

from bot.logging_config import logger


def _parse_order_response(response: Dict[str, Any]) -> Dict[str, Any]:
    """
    Binance API ke raw response ko ek clean dictionary mein convert karta hai.

    Args:
        response: Binance API ka raw response dict

    Returns:
        Clean, user-friendly response dictionary
    """
    # response se zaroori fields nikal rahe hain
    return {
        "order_id":       response.get("orderId", "N/A"),
        "symbol":         response.get("symbol", "N/A"),
        "status":         response.get("status", "N/A"),
        "side":           response.get("side", "N/A"),
        "type":           response.get("type", "N/A"),
        "executed_qty":   response.get("executedQty", "0"),
        "orig_qty":       response.get("origQty", "0"),
        "avg_price":      response.get("avgPrice", "0"),
        "price":          response.get("price", "0"),
        "time_in_force":  response.get("timeInForce", "N/A"),
        "client_order_id": response.get("clientOrderId", "N/A"),
        "update_time":    response.get("updateTime", "N/A"),
        "raw":            response,  # poora raw response bhi save karo debugging ke liye
    }


def place_market_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
) -> Dict[str, Any]:
    """
    Binance Futures Testnet par MARKET order place karta hai.

    MARKET order immediately current market price par execute hota hai.

    Args:
        client: Authenticated Binance Client object
        symbol: Trading pair jaise BTCUSDT
        side: BUY ya SELL
        quantity: Order ki quantity

    Returns:
        Parsed order response dictionary

    Raises:
        BinanceAPIException: Agar API error aaye
        BinanceOrderException: Agar order invalid ho
        Exception: Koi bhi unexpected error
    """
    # request log kar rahe hain — traceability ke liye
    logger.info(
        f"MARKET ORDER REQUEST | Symbol: {symbol} | Side: {side} | Qty: {quantity}"
    )

    try:
        # Binance futures par market order place karo
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=quantity,
        )

        # response ko clean format mein parse karo
        parsed = _parse_order_response(response)

        # successful response log karo
        logger.info(
            f"MARKET ORDER SUCCESS | OrderID: {parsed['order_id']} | "
            f"Status: {parsed['status']} | ExecutedQty: {parsed['executed_qty']} | "
            f"AvgPrice: {parsed['avg_price']}"
        )

        return parsed

    except BinanceOrderException as order_err:
        # order specific error — original exception re-raise karo taaki code preserve rahe
        logger.error(
            f"MARKET ORDER FAILED (OrderException) | Symbol: {symbol} | "
            f"Error: {order_err.message} | Code: {order_err.code}"
        )
        raise

    except BinanceAPIException as api_err:
        # Binance API se general error — original exception re-raise karo
        logger.error(
            f"MARKET ORDER FAILED (APIException) | Symbol: {symbol} | "
            f"Error: {api_err.message} | Code: {api_err.code}"
        )
        raise

    except Exception as err:
        # koi bhi aur unexpected error
        logger.error(
            f"MARKET ORDER FAILED (UnexpectedError) | Symbol: {symbol} | Error: {err}"
        )
        raise RuntimeError(f"Market order mein unexpected error aaya: {err}") from err


def place_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """
    Binance Futures Testnet par LIMIT order place karta hai.

    LIMIT order tab execute hota hai jab market price specified price par aaye.

    Args:
        client: Authenticated Binance Client object
        symbol: Trading pair jaise BTCUSDT
        side: BUY ya SELL
        quantity: Order ki quantity
        price: Woh price jis par order execute hona chahiye
        time_in_force: GTC (Good Till Cancel) default hai

    Returns:
        Parsed order response dictionary

    Raises:
        BinanceAPIException: Agar API error aaye
        BinanceOrderException: Agar order invalid ho
        Exception: Koi bhi unexpected error
    """
    # request log kar rahe hain
    logger.info(
        f"LIMIT ORDER REQUEST | Symbol: {symbol} | Side: {side} | "
        f"Qty: {quantity} | Price: {price} | TIF: {time_in_force}"
    )

    try:
        # Binance futures par limit order place karo
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="LIMIT",
            quantity=quantity,
            price=price,
            timeInForce=time_in_force,
        )

        # response ko clean format mein parse karo
        parsed = _parse_order_response(response)

        # successful response log karo
        logger.info(
            f"LIMIT ORDER SUCCESS | OrderID: {parsed['order_id']} | "
            f"Status: {parsed['status']} | Price: {parsed['price']} | "
            f"OrigQty: {parsed['orig_qty']}"
        )

        return parsed

    except BinanceOrderException as order_err:
        # order specific error — original exception re-raise karo
        logger.error(
            f"LIMIT ORDER FAILED (OrderException) | Symbol: {symbol} | "
            f"Error: {order_err.message} | Code: {order_err.code}"
        )
        raise

    except BinanceAPIException as api_err:
        # Binance API general error — original exception re-raise karo
        logger.error(
            f"LIMIT ORDER FAILED (APIException) | Symbol: {symbol} | "
            f"Error: {api_err.message} | Code: {api_err.code}"
        )
        raise

    except Exception as err:
        # unexpected error
        logger.error(
            f"LIMIT ORDER FAILED (UnexpectedError) | Symbol: {symbol} | Error: {err}"
        )
        raise RuntimeError(f"Limit order mein unexpected error aaya: {err}") from err
