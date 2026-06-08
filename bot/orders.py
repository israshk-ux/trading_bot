"""Order placement service for Binance Futures Testnet."""

from __future__ import annotations

from decimal import Decimal
from logging import Logger
from typing import Any

import requests
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.validators import OrderInput


class OrderPlacementError(RuntimeError):
    """Raised when an order cannot be placed successfully."""


def decimal_to_binance_str(value: Decimal) -> str:
    """Convert Decimal values into Binance-friendly plain strings."""
    return format(value.normalize(), "f")


class OrderService:
    """Service responsible for building and submitting futures orders."""

    def __init__(self, client: Client, logger: Logger) -> None:
        self.client = client
        self.logger = logger

    def place_order(self, order_input: OrderInput) -> dict[str, Any]:
        """Place a MARKET or LIMIT order and return Binance's response."""
        params: dict[str, Any] = {
            "symbol": order_input.symbol,
            "side": order_input.side,
            "type": order_input.order_type,
            "quantity": decimal_to_binance_str(order_input.quantity),
        }

        if order_input.order_type == "LIMIT":
            if order_input.price is None:
                raise OrderPlacementError("LIMIT orders require a price.")
            params["price"] = decimal_to_binance_str(order_input.price)
            params["timeInForce"] = "GTC"

        self.logger.info("API request: futures_create_order params=%s", params)

        try:
            response = self.client.futures_create_order(**params)
        except BinanceAPIException as exc:
            self.logger.error(
                "Binance API error: status_code=%s code=%s message=%s",
                exc.status_code,
                exc.code,
                exc.message,
            )
            raise OrderPlacementError(f"Binance API error: {exc.message}") from exc
        except BinanceRequestException as exc:
            self.logger.error("Binance request error: %s", exc)
            raise OrderPlacementError(
                "Binance request failed. Please check the API endpoint and try again."
            ) from exc
        except requests.exceptions.RequestException as exc:
            self.logger.error("Network error while placing order: %s", exc)
            raise OrderPlacementError(
                "Network error while contacting Binance. Please try again."
            ) from exc
        except Exception as exc:
            self.logger.exception("Unexpected error while placing order.")
            raise OrderPlacementError(
                "Unexpected error while placing the order. Check logs/app.log."
            ) from exc

        self.logger.info("API response: %s", response)
        return response

