"""
Technical indicators computed from OHLCV data.
All functions accept pandas Series/DataFrame and return Series.
"""

import numpy as np
import pandas as pd


def ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=period - 1, adjust=False).mean()
    avg_loss = loss.ewm(com=period - 1, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    """Returns (macd_line, signal_line, histogram)."""
    fast_ema = ema(close, fast)
    slow_ema = ema(close, slow)
    macd_line = fast_ema - slow_ema
    signal_line = ema(macd_line, signal)
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


def bollinger_bands(close: pd.Series, period: int = 20, num_std: float = 2.0):
    """Returns (upper, middle, lower, %B)."""
    middle = close.rolling(period).mean()
    std = close.rolling(period).std()
    upper = middle + num_std * std
    lower = middle - num_std * std
    pct_b = (close - lower) / (upper - lower + 1e-10)
    return upper, middle, lower, pct_b


def atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    prev_close = close.shift(1)
    tr = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    return tr.ewm(com=period - 1, adjust=False).mean()


def stochastic(high: pd.Series, low: pd.Series, close: pd.Series,
               k_period: int = 14, d_period: int = 3):
    """Returns (%K, %D)."""
    lowest_low = low.rolling(k_period).min()
    highest_high = high.rolling(k_period).max()
    k = 100 * (close - lowest_low) / (highest_high - lowest_low + 1e-10)
    d = k.rolling(d_period).mean()
    return k, d


def volume_ratio(volume: pd.Series, period: int = 20) -> pd.Series:
    """Current volume relative to N-period moving average."""
    avg = volume.rolling(period).mean()
    return volume / avg.replace(0, np.nan)


def obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    """On-Balance Volume."""
    direction = np.sign(close.diff()).fillna(0)
    return (direction * volume).cumsum()


def compute_all(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add all technical indicators to a DataFrame with OHLCV columns.
    Returns a new DataFrame with indicator columns appended.
    """
    out = df.copy()
    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    volume = df["Volume"]

    # EMAs
    for p in [5, 20, 50, 200]:
        out[f"ema_{p}"] = ema(close, p)

    # RSI
    out["rsi_14"] = rsi(close, 14)

    # MACD
    out["macd"], out["macd_signal"], out["macd_hist"] = macd(close)

    # Bollinger Bands
    out["bb_upper"], out["bb_mid"], out["bb_lower"], out["bb_pct"] = bollinger_bands(close)

    # ATR (normalized by close price)
    out["atr_14"] = atr(high, low, close, 14)
    out["atr_pct"] = out["atr_14"] / close

    # Stochastic
    out["stoch_k"], out["stoch_d"] = stochastic(high, low, close)

    # Volume indicators
    out["vol_ratio_20"] = volume_ratio(volume, 20)
    out["obv"] = obv(close, volume)
    out["obv_ema"] = ema(out["obv"], 20)

    # Price returns
    for p in [1, 3, 5, 10, 20]:
        out[f"ret_{p}d"] = close.pct_change(p)

    # Price vs EMAs
    out["price_vs_ema20"] = (close - out["ema_20"]) / out["ema_20"]
    out["price_vs_ema50"] = (close - out["ema_50"]) / out["ema_50"]
    out["ema5_vs_ema20"] = (out["ema_5"] - out["ema_20"]) / out["ema_20"]

    return out
