"""Input validation helpers for trading bot CLI arguments."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Optional


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


class ValidationError(ValueError):
    """Raised when user input fails validation."""


@dataclass(frozen=True)
class OrderInput:
    """Validated order input used by the order service."""

    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Optional[Decimal] = None


def _parse_positive_decimal(value: object, field_name: str) -> Decimal:
    """Parse a positive decimal value or raise a clear validation error."""
    if value is None:
        raise ValidationError(f"{field_name} is required.")

    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a valid number.") from exc

    if parsed <= 0:
        raise ValidationError(f"{field_name} must be greater than 0.")

    return parsed


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: object,
    price: object | None = None,
) -> OrderInput:
    """Validate raw CLI input and return normalized order input."""
    normalized_symbol = (symbol or "").strip().upper()
    normalized_side = (side or "").strip().upper()
    normalized_order_type = (order_type or "").strip().upper()

    if not normalized_symbol:
        raise ValidationError("symbol must not be empty.")

    if normalized_side not in VALID_SIDES:
        raise ValidationError("side must be BUY or SELL.")

    if normalized_order_type not in VALID_ORDER_TYPES:
        raise ValidationError("order_type must be MARKET or LIMIT.")

    parsed_quantity = _parse_positive_decimal(quantity, "quantity")
    parsed_price: Decimal | None = None

    if normalized_order_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders.")
        parsed_price = _parse_positive_decimal(price, "price")
    elif price is not None:
        parsed_price = _parse_positive_decimal(price, "price")

    return OrderInput(
        symbol=normalized_symbol,
        side=normalized_side,
        order_type=normalized_order_type,
        quantity=parsed_quantity,
        price=parsed_price,
    )

