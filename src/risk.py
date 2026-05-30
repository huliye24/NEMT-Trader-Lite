"""
风控模块：仓位控制、止损、最大回撤、连续亏损。
"""

import numpy as np


def calculate_position_size(account_balance: float,
                            position_pct: float = 0.30) -> float:
    """
    计算单次开仓金额。
    默认使用账户资金的 30%。
    """
    return account_balance * position_pct


def check_stop_loss(entry_price: float, current_price: float,
                    stop_loss_pct: float = 0.06) -> bool:
    """
    检查是否触发止损。
    默认止损: 6%。
    """
    drawdown = (entry_price - current_price) / entry_price
    return drawdown >= stop_loss_pct


def max_drawdown(equity_curve: np.ndarray) -> float:
    """
    计算最大回撤。
    MDD = max(1 - current_value / running_peak)
    """
    peak = np.maximum.accumulate(equity_curve)
    drawdowns = (peak - equity_curve) / peak
    return float(np.max(drawdowns))


def consecutive_losses(trade_pnls: list) -> int:
    """
    统计最大连续亏损次数。
    """
    max_consecutive = 0
    current_streak = 0
    for pnl in trade_pnls:
        if pnl < 0:
            current_streak += 1
            max_consecutive = max(max_consecutive, current_streak)
        else:
            current_streak = 0
    return max_consecutive
