"""Command-line interface for placing Binance Futures Testnet orders."""

from __future__ import annotations

import argparse
import sys
from decimal import Decimal
from typing import Any

from bot.client import MissingCredentialsError, create_binance_client
from bot.logging_config import setup_logging
from bot.orders import OrderPlacementError, OrderService
from bot.validators import OrderInput, ValidationError, validate_order_input


class Colors:
    """ANSI color constants for terminal output."""

    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


def colorize(message: str, color: str) -> str:
    """Return colorized text for terminals that support ANSI codes."""
    return f"{color}{message}{Colors.RESET}"


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="Order side: BUY or SELL")
    parser.add_argument(
        "--order_type",
        required=True,
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", required=False, help="Required for LIMIT orders")
    return parser


def format_decimal(value: Decimal | None) -> str:
    """Format Decimal values for user-facing output."""
    if value is None:
        return "N/A"
    return format(value.normalize(), "f")


def print_order_summary(order_input: OrderInput) -> None:
    """Print a formatted order request summary."""
    print(colorize("\nOrder Request Summary:", Colors.BOLD + Colors.CYAN))
    print(f"- Symbol: {order_input.symbol}")
    print(f"- Side: {order_input.side}")
    print(f"- Order Type: {order_input.order_type}")
    print(f"- Quantity: {format_decimal(order_input.quantity)}")
    if order_input.order_type == "LIMIT":
        print(f"- Price: {format_decimal(order_input.price)}")


def print_order_response(response: dict[str, Any]) -> None:
    """Print important fields from the Binance order response."""
    print(colorize("\nOrder Response:", Colors.BOLD + Colors.CYAN))
    print(f"- orderId: {response.get('orderId', 'N/A')}")
    print(f"- status: {response.get('status', 'N/A')}")
    print(f"- executedQty: {response.get('executedQty', 'N/A')}")
    print(f"- avgPrice: {response.get('avgPrice', 'N/A')}")


def main() -> int:
    """Run the CLI application."""
    logger = setup_logging()
    parser = build_parser()
    args = parser.parse_args()

    try:
        order_input = validate_order_input(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(colorize(f"Validation error: {exc}", Colors.RED), file=sys.stderr)
        print(colorize("FAILED", Colors.RED))
        return 2

    print_order_summary(order_input)

    try:
        client = create_binance_client(logger)
        service = OrderService(client=client, logger=logger)
        response = service.place_order(order_input)
    except MissingCredentialsError as exc:
        print(colorize(f"Authentication error: {exc}", Colors.RED), file=sys.stderr)
        print(colorize("FAILED", Colors.RED))
        return 1
    except OrderPlacementError as exc:
        print(colorize(f"Order failed: {exc}", Colors.RED), file=sys.stderr)
        print(colorize("FAILED", Colors.RED))
        return 1
    except Exception:
        logger.exception("Unexpected application error.")
        print(
            colorize(
                "Unexpected error. Please check logs/app.log for details.",
                Colors.RED,
            ),
            file=sys.stderr,
        )
        print(colorize("FAILED", Colors.RED))
        return 1

    print_order_response(response)
    print(colorize("\nSUCCESS", Colors.GREEN + Colors.BOLD))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

