# Binance Futures Testnet Trading Bot

A production-quality, simplified Python trading bot for placing orders on Binance USDT-M Futures Testnet using the `python-binance` library.

The application supports:

- MARKET orders
- LIMIT orders
- BUY and SELL sides
- CLI input with `argparse`
- Input validation with clear messages
- File logging in `logs/app.log`
- User-friendly terminal output
- Binance API, authentication, network, and unexpected error handling

## Project Structure

```text
trading_bot/
|
+-- bot/
|   +-- __init__.py
|   +-- client.py
|   +-- orders.py
|   +-- validators.py
|   +-- logging_config.py
|
+-- logs/
|   +-- app.log
|
+-- .env
+-- cli.py
+-- requirements.txt
+-- README.md
```

## Installation

### 1. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Variables

Create or update the `.env` file in the project root:

```env
BINANCE_API_KEY=your_key
BINANCE_SECRET_KEY=your_secret
```

Never commit real API keys to a public repository.

## How to Obtain Binance Futures Testnet API Keys

1. Visit the Binance Futures Testnet site: <https://testnet.binancefuture.com>
2. Sign in with a Binance testnet account.
3. Open the API Key section.
4. Generate a new API key and secret key.
5. Copy the values into the `.env` file.
6. Make sure the keys are for Futures Testnet, not Binance Spot or production Futures.

## Run MARKET Order Examples

BUY MARKET:

```bash
python cli.py --symbol BTCUSDT --side BUY --order_type MARKET --quantity 0.01
```

SELL MARKET:

```bash
python cli.py --symbol BTCUSDT --side SELL --order_type MARKET --quantity 0.01
```

## Run LIMIT Order Examples

BUY LIMIT:

```bash
python cli.py --symbol BTCUSDT --side BUY --order_type LIMIT --quantity 0.01 --price 50000
```

SELL LIMIT:

```bash
python cli.py --symbol BTCUSDT --side SELL --order_type LIMIT --quantity 0.01 --price 50000
```

## Output Format

The CLI prints an order request summary, selected response fields, and a final status.

Example:

```text
Order Request Summary:
- Symbol: BTCUSDT
- Side: BUY
- Order Type: MARKET
- Quantity: 0.01

Order Response:
- orderId: 123456789
- status: FILLED
- executedQty: 0.010
- avgPrice: 50000.10

SUCCESS
```

For failed validation or API calls, the app prints a friendly error and ends with:

```text
FAILED
```

## Logging

Logs are written to:

```text
logs/app.log
```

The logger records:

- API requests
- API responses
- Validation errors
- Binance API errors
- Network errors
- Authentication errors
- Unexpected exceptions

The included `logs/app.log` contains sample entries for one MARKET order and one LIMIT order.

## Validation Rules

The CLI validates:

- `symbol` must not be empty
- `side` must be `BUY` or `SELL`
- `order_type` must be `MARKET` or `LIMIT`
- `quantity` must be greater than `0`
- `price` is required for `LIMIT` orders
- `price` must be greater than `0` when provided

## Architecture Notes

- `bot/client.py` loads credentials and configures the Binance Futures Testnet client.
- `bot/orders.py` builds and submits MARKET and LIMIT orders.
- `bot/validators.py` normalizes and validates CLI input.
- `bot/logging_config.py` configures rotating file logging.
- `cli.py` handles argument parsing, formatted output, and user-facing errors.

## Assumptions Made

- This bot targets Binance USDT-M Futures Testnet only.
- LIMIT orders use `timeInForce=GTC`.
- The bot places standard one-way mode orders using Binance defaults.
- Quantity and price precision are validated by Binance after local positive-number checks, because valid precision differs by symbol.
- Real API credentials must be supplied by the user in `.env`.
