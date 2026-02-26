# yeh module Binance client banata aur manage karta hai
# environment variables se API keys padhega aur testnet se connect karega

import os
from typing import Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv

from bot.logging_config import logger
from config import BASE_URL

# .env file se environment variables load karo
load_dotenv()


class BinanceClientWrapper:
    """
    Binance Futures Testnet ke liye authenticated client wrapper.

    Yeh class API keys ko securely load karti hai aur
    ek tested Binance client object return karti hai.
    """

    def __init__(self) -> None:
        # API keys environment variables se padhte hain — hardcode nahi karte
        self._api_key: Optional[str] = os.getenv("API_KEY")
        self._api_secret: Optional[str] = os.getenv("API_SECRET")
        self.client: Optional[Client] = None

    def _validate_keys(self) -> None:
        """
        Check karta hai ki API keys set hain ya nahi.
        Agar missing hain to clear error deta hai.
        """
        # agar API key nahi mili to ruk jao
        if not self._api_key:
            raise EnvironmentError(
                "API_KEY environment variable set nahi hai. "
                ".env file check karo ya export karo."
            )
        # agar API secret nahi mila to ruk jao
        if not self._api_secret:
            raise EnvironmentError(
                "API_SECRET environment variable set nahi hai. "
                ".env file check karo ya export karo."
            )

    def connect(self) -> Client:
        """
        Binance Testnet se connection banata hai aur client return karta hai.

        Returns:
            Authenticated Binance Client object

        Raises:
            EnvironmentError: API keys missing hone par
            BinanceAPIException: Connection fail hone par
            ConnectionError: Network issue hone par
        """
        # pehle keys validate kar lo
        self._validate_keys()

        logger.info("Binance Futures Testnet se connect ho raha hai...")

        try:
            # testnet ke liye testnet=True parameter use karte hain
            self.client = Client(
                api_key=self._api_key,
                api_secret=self._api_secret,
                testnet=True,
                requests_params={"timeout": 10},
            )

            # futures testnet ka custom base URL set karte hain
            self.client.FUTURES_URL = BASE_URL + "/fapi"

            logger.info("Binance Testnet se successfully connect ho gaya.")
            return self.client

        except BinanceAPIException as api_err:
            # Binance API ne error diya — original exception re-raise karo
            logger.error(f"Binance API connection error: {api_err}")
            raise

        except Exception as err:
            # koi aur unexpected error aaya
            logger.error(f"Unexpected connection error: {err}")
            raise ConnectionError(
                f"Binance se connect nahi ho saka. Network check karo. Error: {err}"
            )

    def get_client(self) -> Client:
        """
        Agar client pehle se bana hua hai to wahi return karo,
        warna naya banao (lazy initialization).
        """
        # client pehle se exist karta hai to dobara connect mat karo
        if self.client is None:
            return self.connect()
        return self.client
