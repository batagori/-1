# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python library of technical indicators computed from OHLCV (Open, High, Low, Close, Volume) market data. The library is designed to work with pandas DataFrames and Series, as typically returned by `yfinance`.

## Setup

```bash
pip install -r requirements.txt
```

## Architecture

The entire library lives in `src/indicators.py`. All functions accept pandas `Series` or `DataFrame` inputs and return `Series` or tuples of `Series`.

**Key design pattern:** Individual indicator functions (e.g. `ema`, `rsi`, `macd`) are standalone and composable. `compute_all(df)` is the high-level entry point that applies every indicator to an OHLCV DataFrame and returns a new DataFrame with all indicator columns appended.

**Expected DataFrame schema for `compute_all`:** columns named `Open`, `High`, `Low`, `Close`, `Volume` (title-case, as returned by `yfinance`).

**Indicators implemented:**
- EMAs (5, 20, 50, 200-period)
- RSI (14-period) — uses Wilder smoothing via `ewm(com=period-1)`
- MACD (12/26/9) — returns `(macd_line, signal_line, histogram)`
- Bollinger Bands (20-period, 2σ) — returns `(upper, middle, lower, %B)`
- ATR (14-period, Wilder smoothing) and ATR as % of close
- Stochastic %K/%D
- Volume ratio (current vs 20-period MA) and OBV with its EMA
- Rolling returns for 1, 3, 5, 10, 20-day periods
- Price vs EMA ratios (ema20, ema50) and EMA5 vs EMA20 spread
