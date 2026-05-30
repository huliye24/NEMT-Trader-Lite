"""
NEMT Trader Lite V0.1 — 主入口
一键运行：数据获取 → 指标计算 → 策略信号 → 回测 → 报告 → 图表
"""

import sys
import os

# 修复 Windows 终端中文编码问题
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import matplotlib
matplotlib.use("Agg")  # 无 GUI 后端，适合服务器 / PyCharm 终端运行

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path

from src.data_fetcher import load_or_fetch
from src.indicators import add_all_indicators
from src.strategy import sma_dci_baseline
from src.backtest import Backtest
from src.report import print_summary, save_markdown_report


def save_equity_curve(result, chart_path: str = "output/charts/equity_curve.png") -> None:
    """保存资金曲线图"""
    Path(chart_path).parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(result.equity_curve.index, result.equity_curve.values,
            color="#1f77b4", linewidth=1.2, label="Equity")
    ax.axhline(y=result.initial_capital, color="gray", linestyle="--",
               linewidth=0.8, label=f"Initial ({result.initial_capital:.0f})")
    ax.fill_between(result.equity_curve.index, result.initial_capital,
                    result.equity_curve.values,
                    where=(result.equity_curve.values >= result.initial_capital),
                    color="green", alpha=0.12)
    ax.fill_between(result.equity_curve.index, result.initial_capital,
                    result.equity_curve.values,
                    where=(result.equity_curve.values < result.initial_capital),
                    color="red", alpha=0.12)

    ax.set_title("NEMT Trader Lite — Equity Curve", fontsize=14, fontweight="bold")
    ax.set_xlabel("Time")
    ax.set_ylabel("Equity (USDT)")
    ax.legend()
    ax.xaxis.set_major_formatter(mdates.AutoDateFormatter(mdates.AutoDateLocator()))
    fig.autofmt_xdate()
    plt.tight_layout()
    plt.savefig(chart_path, dpi=150)
    plt.close()
    print(f"[main] 资金曲线图已保存到 {chart_path}")


def main():
    print("=" * 50)
    print("  NEMT Trader Lite V0.1")
    print("  个人量化交易研究系统")
    print("=" * 50)

    # 1. 获取数据
    print("\n>>> [1/5] 获取数据...")
    df = load_or_fetch(symbol="BTCUSDT", interval="1h", limit=1000,
                       save_path="data/btc_1h.csv")

    # 2. 计算指标
    print("\n>>> [2/5] 计算指标...")
    df = add_all_indicators(df, sma_fast=20, sma_slow=60, dci_window=24, atr_window=14)
    print(f"  指标计算完成，当前数据量: {len(df)}")

    # 3. 生成策略信号
    print("\n>>> [3/5] 生成策略信号...")
    df = sma_dci_baseline(df, dci_entry=0.60, dci_exit=0.50)
    signal_count = df["entry"].sum()
    print(f"  共生成 {signal_count} 个入场信号")

    # 4. 执行回测
    print("\n>>> [4/5] 执行回测...")
    bt = Backtest(initial_capital=10000.0, position_pct=0.30,
                  commission=0.001, stop_loss_pct=0.06)
    result = bt.run(df)
    print(f"  回测完成，共执行 {result.total_trades} 笔交易")

    # 5. 生成报告 & 图表
    print("\n>>> [5/5] 生成报告与图表...")
    print_summary(result)
    save_markdown_report(result, df, "output/reports/backtest_report.md")
    save_equity_curve(result, "output/charts/equity_curve.png")

    print("\n>>> 全部完成。")
    print("  查看报告: output/reports/backtest_report.md")
    print("  查看图表: output/charts/equity_curve.png")
    print("  查看数据: data/btc_1h.csv")


if __name__ == "__main__":
    main()
