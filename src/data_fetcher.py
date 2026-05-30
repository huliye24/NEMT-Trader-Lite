"""
数据获取模块：从 Binance 获取 BTCUSDT K 线数据，或生成模拟数据离线运行。
"""

import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
from pathlib import Path


def fetch_binance_klines(symbol: str = "BTCUSDT", interval: str = "1h", limit: int = 1000) -> pd.DataFrame:
    """
    从 Binance 公开 API 获取 K 线数据。
    如果请求失败，返回 None。
    """
    url = "https://api.binance.com/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit
    }
    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        df = pd.DataFrame(data, columns=[
            "open_time", "open", "high", "low", "close", "volume",
            "close_time", "quote_volume", "trades", "taker_buy_base",
            "taker_buy_quote", "ignore"
        ])
        df["datetime"] = pd.to_datetime(df["open_time"], unit="ms")
        df["open"] = df["open"].astype(float)
        df["high"] = df["high"].astype(float)
        df["low"] = df["low"].astype(float)
        df["close"] = df["close"].astype(float)
        df["volume"] = df["volume"].astype(float)
        return df[["datetime", "open", "high", "low", "close", "volume"]]
    except Exception as e:
        print(f"[data_fetcher] Binance API 请求失败: {e}")
        return None


def generate_demo_data(n: int = 1000) -> pd.DataFrame:
    """
    生成模拟的 BTC 行情数据。
    使用几何布朗运动 + 随机波动，模拟真实的价格走势。
    """
    np.random.seed(42)
    close = 60000.0
    closes = []
    opens = []
    highs = []
    lows = []
    volumes = []

    start_time = datetime(2024, 1, 1, 0, 0)

    for i in range(n):
        # 收益率: 均值回归 + 随机噪声
        ret = np.random.normal(0, 0.015)
        close = close * (1 + ret)
        close = max(close, 1000.0)  # 防止价格归零

        open_price = close * (1 + np.random.normal(0, 0.002))
        daily_high = max(open_price, close) * (1 + abs(np.random.normal(0, 0.005)))
        daily_low = min(open_price, close) * (1 - abs(np.random.normal(0, 0.005)))
        volume = np.random.uniform(100, 5000)

        closes.append(round(close, 2))
        opens.append(round(open_price, 2))
        highs.append(round(daily_high, 2))
        lows.append(round(daily_low, 2))
        volumes.append(round(volume, 2))

    dt_index = [start_time + timedelta(hours=i) for i in range(n)]

    df = pd.DataFrame({
        "datetime": dt_index,
        "open": opens,
        "high": highs,
        "low": lows,
        "close": closes,
        "volume": volumes
    })
    return df


def load_or_fetch(symbol: str = "BTCUSDT", interval: str = "1h", limit: int = 1000,
                  save_path: str = "data/btc_1h.csv") -> pd.DataFrame:
    """
    主入口：尝试从 Binance 获取数据，失败则生成 demo 数据。
    结果保存到 CSV。
    """
    # 确保数据目录存在
    Path(save_path).parent.mkdir(parents=True, exist_ok=True)

    df = fetch_binance_klines(symbol, interval, limit)
    if df is None or df.empty:
        print("[data_fetcher] 使用模拟数据（离线模式）")
        df = generate_demo_data(limit)
    else:
        print(f"[data_fetcher] 成功从 Binance 获取 {len(df)} 条 {symbol} {interval} 数据")

    df.to_csv(save_path, index=False)
    print(f"[data_fetcher] 数据已保存到 {save_path}")
    return df


if __name__ == "__main__":
    df = load_or_fetch()
    print(df.head())
    print(f"\n数据形状: {df.shape}")
