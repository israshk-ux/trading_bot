"""Binance Futures Testnet client factory."""

from __future__ import annotations

import os
from logging import Logger

from binance.client import Client
from dotenv import load_dotenv


BINANCE_FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"
BINANCE_FUTURES_TESTNET_API_URL = f"{BINANCE_FUTURES_TESTNET_BASE_URL}/fapi"


class MissingCredentialsError(RuntimeError):
    """Raised when Binance API credentials are not configured."""


def create_binance_client(logger: Logger) -> Client:
    """Create a python-binance client configured for USDT-M Futures Testnet."""
    load_dotenv()

    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    secret_key = os.getenv("BINANCE_SECRET_KEY", "").strip()

    if not api_key or not secret_key:
        logger.error("Authentication error: missing Binance API credentials.")
        raise MissingCredentialsError(
            "Binance API credentials are missing. Set BINANCE_API_KEY and "
            "BINANCE_SECRET_KEY in your .env file."
        )

    client = Client(api_key=api_key, api_secret=secret_key, testnet=True)
    client.FUTURES_URL = BINANCE_FUTURES_TESTNET_API_URL

    logger.info(
        "Created Binance Futures Testnet client with base_url=%s futures_url=%s",
        BINANCE_FUTURES_TESTNET_BASE_URL,
        BINANCE_FUTURES_TESTNET_API_URL,
    )
    return client
