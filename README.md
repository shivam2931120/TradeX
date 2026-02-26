# TradeX — Binance Futures Testnet Trading Bot

A CLI + GUI Python app to place **MARKET** and **LIMIT** orders on **Binance Futures Testnet (USDT-M)**.

---

## Features
- BUY / SELL Market & Limit orders
- Works with **any Futures pair** — `BTCUSDT`, `ETHUSDT`, `SOLUSDT`, `BNBUSDT`, etc.
- Input validation with clear error messages
- Rotating file logs (`logs/trading.log`)
- Desktop GUI (`ui_tk.py`) + CLI (`cli.py`)
- Hinglish comments throughout the code

---

## Setup

```bash
git clone https://github.com/shivam2931120/TradeX.git
cd TradeX
python3 -m venv venv
venv/bin/pip install -r requirements.txt
cp .env.example .env   # add your Testnet API keys
```

**Get Testnet API keys:** https://testnet.binancefuture.com → Login → API Management → Generate Key

---

## Run

### GUI
```bash
./ui.sh
```

### CLI
```bash
# Market order
venv/bin/python3 cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# Limit order
venv/bin/python3 cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 2500
```

---

## Supported Symbols (examples)
| Symbol | Asset |
|--------|-------|
| BTCUSDT | Bitcoin |
| ETHUSDT | Ethereum |
| SOLUSDT | Solana |
| BNBUSDT | BNB |
| XRPUSDT | XRP |
| Any USDT-M pair on Binance Futures Testnet | ✓ |

---

## Project Structure
```
TradeX/
├── bot/                  # client, orders, validators, logging
├── cli.py                # CLI entry point
├── ui_tk.py              # Desktop GUI (tkinter)
├── ui.sh                 # GUI launcher
├── config.py             # constants
├── logs/trading.log      # auto-generated logs
├── .env.example          # API key template
└── requirements.txt
```

---

## Tech Stack
`python-binance` · `python-dotenv` · `tkinter` (stdlib) · `argparse` (stdlib)

---

> ⚠ Uses **testnet only** — no real funds. Never commit your `.env` file.
