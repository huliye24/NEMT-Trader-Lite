"""
策略模块：SMA + DCI 基线策略
只做多，不做空。
"""

import pandas as pd


def sma_dci_baseline(df: pd.DataFrame,
                     dci_entry: float = 0.60,
                     dci_exit: float = 0.50) -> pd.DataFrame:
    """
    SMA + DCI 基线策略。

    入场条件:
        - close > SMA_20
        - SMA_20 > SMA_60
        - DCI > dci_entry (默认 0.60)

    离场条件:
        - close < SMA_20
        - 或 DCI < dci_exit (默认 0.50)

    返回 DataFrame，新增字段:
        - signal:  1 = 持有, 0 = 空仓
        - entry:   True = 入场信号
        - exit:    True = 离场信号
    """
    df = df.copy()

    # 计算入场 / 离场条件
    entry_cond = (
        (df["close"] > df["sma_fast"]) &
        (df["sma_fast"] > df["sma_slow"]) &
        (df["dci"] > dci_entry)
    )

    exit_cond = (
        (df["close"] < df["sma_fast"]) |
        (df["dci"] < dci_exit)
    )

    # 生成信号：0 = 空仓, 1 = 持有
    signal = pd.Series(0, index=df.index)
    in_position = False

    for i in range(len(df)):
        if not in_position and entry_cond.iloc[i]:
            in_position = True
        elif in_position and exit_cond.iloc[i]:
            in_position = False
        signal.iloc[i] = 1 if in_position else 0

    df["signal"] = signal.astype(int)

    # 入场点：信号从 0 变成 1
    df["entry"] = (df["signal"].diff() == 1)

    # 离场点：信号从 1 变成 0
    df["exit"] = (df["signal"].diff() == -1)

    return df
