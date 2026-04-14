# Trading Bot - Binance Futures Testnet (USDT-M)

A production-ready Python CLI application for trading on the Binance Futures Testnet (USDT-M). This bot supports various order types, structured logging, and input validation with a clean client/API layer separation.

## Project Structure

```text
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance client wrapper (python-binance + testnet config)
│   ├── orders.py          # All order placement logic (market, limit, stop-limit, OCO, twap, grid)
│   ├── validators.py      # Input validation for all CLI parameters
│   └── logging_config.py  # Structured logging setup (logs to file + console)
├── cli.py                 # CLI entry point (argparse + Typer enhanced UX)
├── README.md
├── requirements.txt
├── .env.example
└── logs/
    └── trading_bot.log    # Auto-created on first run
```

## Setup Steps

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   - Copy `.env.example` to `.env`.
   - Add your Binance Testnet API keys:
     ```bash
     cp .env.example .env
     ```

3. **Get Testnet Keys**:
   - Register at [Binance Futures Testnet](https://testnet.binancefuture.com) to obtain your API key and secret.

## Usage

### Non-Interactive Mode (argparse)

Run the bot with specific arguments for automated execution:

```bash
# Market Order
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Limit Order
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 65000

# Stop-Limit Order
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --stop-price 60000 --limit-price 59800

# OCO Order (Simulated via Batch)
python cli.py --symbol BTCUSDT --side BUY --type OCO --quantity 0.001 --price 70000 --stop-price 58000 --stop-limit-price 57800

# TWAP Order
python cli.py --symbol BTCUSDT --side BUY --type TWAP --quantity 0.1 --slices 5 --interval 60

# Grid Order
python cli.py --symbol BTCUSDT --side BUY --type GRID --quantity 0.01 --levels 5 --price-step 500 --base-price 60000
```

### Interactive Menu Mode (Typer)

Run the bot without arguments to start the interactive menu:

```bash
python cli.py
```

Features:
- Validated inputs for every field.
- Connection status checker.
- Recent log viewer.
- Persistent loop until exit.

## Logging

Logs are stored in `logs/trading_bot.log`. The log format includes timestamps, log levels, and detailed event descriptions.

### Sample Log Output
```text
2026-04-14 22:01:13 | DEBUG    | trading_bot | Placing MARKET BUY order for BTCUSDT, quantity: 0.001
2026-04-14 22:01:14 | ERROR    | trading_bot | API Error -2014: API-key format invalid.
2026-04-14 22:01:16 | DEBUG    | trading_bot | Placing LIMIT SELL order for BTCUSDT, quantity: 0.001, price: 65000.0
2026-04-14 22:01:17 | ERROR    | trading_bot | API Error -2014: API-key format invalid.
```

## Assumptions & Constraints
- **USDT-M Futures Only**: Performance and endpoints are tailored for USDT-M futures on the Testnet.
- **Quantity in Base Asset**: Quantities should be specified in the base asset (e.g., BTC for BTCUSDT).
- **Testnet Base URL**: Uses `https://testnet.binancefuture.com`.
- **Error Handling**: Gracefully handles insufficient balance, invalid symbols, and rate limits.
- **OCO Emulation**: Since Binance Futures doesn't have a native OCO, it's implemented as a batch order of a Limit and a Stop-Limit order.
