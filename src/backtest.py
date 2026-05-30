"""
回测引擎：基于策略信号执行模拟交易，计算绩效指标。
只做现货多头，无杠杆。
"""

import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from typing import List

from src.risk import calculate_position_size, check_stop_loss


@dataclass
class Trade:
    """单笔交易记录"""
    entry_time: pd.Timestamp
    entry_price: float
    exit_time: pd.Timestamp
    exit_price: float
    pnl: float
    pnl_pct: float
    reason: str


@dataclass
class BacktestResult:
    """回测结果"""
    initial_capital: float
    final_capital: float
    total_return: float
    max_drawdown: float
    win_rate: float
    profit_factor: float
    total_trades: int
    avg_win: float
    avg_loss: float
    max_consecutive_losses: int
    equity_curve: pd.Series
    trades: List[Trade]


class Backtest:
    """
    简单事件驱动回测引擎。

    参数:
        initial_capital: 初始资金 (默认 10000 USDT)
        position_pct:   每次开仓使用的资金比例 (默认 0.30)
        commission:     手续费率 (默认 0.001, 即 0.1%)
        stop_loss_pct:  止损比例 (默认 0.06, 即 6%)
    """

    def __init__(self,
                 initial_capital: float = 10000.0,
                 position_pct: float = 0.30,
                 commission: float = 0.001,
                 stop_loss_pct: float = 0.06):
        self.initial_capital = initial_capital
        self.position_pct = position_pct
        self.commission = commission
        self.stop_loss_pct = stop_loss_pct

    def run(self, df: pd.DataFrame) -> BacktestResult:
        """
        执行回测。

        遍历每一根 K 线：
        - 入场：signal 从 0->1 时买入
        - 离场：signal 从 1->0 或触发止损时卖出
        - 记录 equity curve 和每笔交易
        """
        capital = self.initial_capital
        equity_curve = []
        trades: List[Trade] = []

        in_position = False
        entry_price = 0.0
        position_qty = 0.0
        entry_idx = 0

        for i in range(len(df)):
            row = df.iloc[i]

            # 入场信号
            if not in_position and row["entry"]:
                position_value = calculate_position_size(capital, self.position_pct)
                entry_price = row["close"]
                position_qty = position_value * (1 - self.commission) / entry_price
                capital -= position_value  # 扣除开仓资金
                in_position = True
                entry_idx = i

            # 离场信号 或 止损
            elif in_position:
                exit_price = row["close"]
                exit_reason = "signal"

                # 检查止损
                if check_stop_loss(entry_price, exit_price, self.stop_loss_pct):
                    exit_reason = "stop_loss"

                # 检查是否应该离场
                should_exit = row["exit"] or exit_reason == "stop_loss"

                if should_exit:
                    proceeds = position_qty * exit_price * (1 - self.commission)
                    capital += proceeds
                    pnl = proceeds - (position_qty * entry_price)
                    pnl_pct = (exit_price - entry_price) / entry_price

                    trades.append(Trade(
                        entry_time=df.iloc[entry_idx]["datetime"],
                        entry_price=entry_price,
                        exit_time=row["datetime"],
                        exit_price=exit_price,
                        pnl=pnl,
                        pnl_pct=pnl_pct,
                        reason=exit_reason
                    ))

                    in_position = False
                    entry_price = 0.0
                    position_qty = 0.0

            # 记录 equity：如果在持仓则按市价估值
            if in_position:
                unrealized = position_qty * row["close"]
                equity_curve.append(capital + unrealized)
            else:
                equity_curve.append(capital)

        # 如果回测结束时还在持仓，按最后价格平仓
        if in_position:
            exit_price = df.iloc[-1]["close"]
            proceeds = position_qty * exit_price * (1 - self.commission)
            capital += proceeds
            pnl = proceeds - (position_qty * entry_price)
            pnl_pct = (exit_price - entry_price) / entry_price
            trades.append(Trade(
                entry_time=df.iloc[entry_idx]["datetime"],
                entry_price=entry_price,
                exit_time=df.iloc[-1]["datetime"],
                exit_price=exit_price,
                pnl=pnl,
                pnl_pct=pnl_pct,
                reason="end_of_data"
            ))
            equity_curve[-1] = capital  # 修正最后一点

        equity_series = pd.Series(equity_curve, index=df.index)

        # 计算统计指标
        final_capital = equity_series.iloc[-1]
        total_return = (final_capital - self.initial_capital) / self.initial_capital

        # 最大回撤
        peak = equity_series.expanding().max()
        dd = (peak - equity_series) / peak
        mdd = float(dd.max())

        # 交易统计
        total_trades = len(trades)
        if total_trades > 0:
            wins = [t for t in trades if t.pnl > 0]
            losses = [t for t in trades if t.pnl <= 0]
            win_rate = len(wins) / total_trades
            avg_win = np.mean([t.pnl for t in wins]) if wins else 0.0
            avg_loss = abs(np.mean([t.pnl for t in losses])) if losses else 0.0
            total_win = sum(t.pnl for t in wins)
            total_loss = abs(sum(t.pnl for t in losses))
            profit_factor = total_win / total_loss if total_loss > 0 else float("inf")

            # 最大连续亏损
            pnl_list = [t.pnl for t in trades]
            max_consecutive = 0
            streak = 0
            for p in pnl_list:
                if p < 0:
                    streak += 1
                    max_consecutive = max(max_consecutive, streak)
                else:
                    streak = 0
        else:
            win_rate = 0.0
            avg_win = 0.0
            avg_loss = 0.0
            profit_factor = 0.0
            max_consecutive = 0

        return BacktestResult(
            initial_capital=self.initial_capital,
            final_capital=final_capital,
            total_return=total_return,
            max_drawdown=mdd,
            win_rate=win_rate,
            profit_factor=profit_factor,
            total_trades=total_trades,
            avg_win=avg_win,
            avg_loss=avg_loss,
            max_consecutive_losses=max_consecutive,
            equity_curve=equity_series,
            trades=trades
        )
