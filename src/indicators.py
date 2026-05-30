"""
技术指标计算模块：
- SMA (简单移动平均线)
- 收益率
- 波动率
- DCI (方向一致性指数)
- ATR (平均真实波幅)
"""

import pandas as pd
import numpy as np


def sma(series: pd.Series, window: int) -> pd.Series:
    """简单移动平均线"""
    return series.rolling(window=window).mean()


def returns(series: pd.Series) -> pd.Series:
    """对数收益率（逐期）"""
    return np.log(series / series.shift(1))


def volatility(series: pd.Series, window: int = 24) -> pd.Series:
    """滚动年化波动率（对数收益率的标准差 * sqrt(periods_per_year)）"""
    ret = returns(series)
    # 每小时数据：365 * 24 = 8760 periods/year
    annual_factor = np.sqrt(365 * 24)
    return ret.rolling(window=window).std() * annual_factor


def dci(df: pd.DataFrame, window: int = 24) -> pd.Series:
    """
    方向一致性指数 (Directional Consistency Index)
    DCI = max(上涨K线数, 下跌K线数) / N
    取值范围 [0.5, 1.0]，越大表示方向越一致。
    """
    up = (df["close"] > df["open"]).astype(int)
    dn = (df["close"] < df["open"]).astype(int)
    up_sum = up.rolling(window=window).sum()
    dn_sum = dn.rolling(window=window).sum()
    dci_series = pd.concat([up_sum, dn_sum], axis=1).max(axis=1) / window
    return dci_series


def atr(df: pd.DataFrame, window: int = 14) -> pd.Series:
    """
    平均真实波幅 (Average True Range)
    先计算每根 K 线的 True Range，再做移动平均。
    """
    high = df["high"]
    low = df["low"]
    prev_close = df["close"].shift(1)

    tr1 = high - low
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    return tr.rolling(window=window).mean()


def add_all_indicators(df: pd.DataFrame,
                       sma_fast: int = 20,
                       sma_slow: int = 60,
                       dci_window: int = 24,
                       atr_window: int = 14,
                       vol_window: int = 24) -> pd.DataFrame:
    """
    一次性计算所有指标，并添加到 DataFrame 中。
    """
    df = df.copy()
    df["sma_fast"] = sma(df["close"], sma_fast)
    df["sma_slow"] = sma(df["close"], sma_slow)
    df["return"] = returns(df["close"])
    df["volatility"] = volatility(df["close"], vol_window)
    df["dci"] = dci(df, dci_window)
    df["atr"] = atr(df, atr_window)
    df["dci"] = df["dci"].fillna(0.5)
    return df
