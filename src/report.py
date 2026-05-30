"""
报告模块：终端摘要输出 + Markdown 报告保存。
"""

import os
from pathlib import Path
from src.backtest import BacktestResult


def print_summary(result: BacktestResult) -> None:
    """在终端打印回测摘要"""
    print("\n" + "=" * 60)
    print("  NEMT Trader Lite — 回测摘要")
    print("=" * 60)
    print(f"  初始资金:        {result.initial_capital:>12.2f} USDT")
    print(f"  最终资金:        {result.final_capital:>12.2f} USDT")
    print(f"  总收益率:        {result.total_return:>11.2%}")
    print(f"  最大回撤:        {result.max_drawdown:>11.2%}")
    print(f"  胜率:            {result.win_rate:>11.2%}")
    print(f"  盈亏比:          {result.profit_factor:>12.2f}")
    print(f"  交易次数:        {result.total_trades:>12}")
    print(f"  平均盈利:        {result.avg_win:>12.2f} USDT")
    print(f"  平均亏损:        {result.avg_loss:>12.2f} USDT")
    print(f"  最大连续亏损次数:{result.max_consecutive_losses:>8}")
    print("=" * 60)


def save_markdown_report(result: BacktestResult, df,
                         report_path: str = "output/reports/backtest_report.md") -> None:
    """
    保存 Markdown 格式的回测报告。
    """
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)

    # 风险判断
    if result.total_return > 0 and result.max_drawdown < 0.20 and result.win_rate > 0.40:
        risk_judgment = "策略表现可接受，可以进入模拟盘观察。"
    else:
        risk_judgment = "策略表现不理想，建议优化后再进入模拟盘。"

    issues = []
    if result.max_drawdown > 0.20:
        issues.append("- 最大回撤超过 20%，需关注风险控制。")
    if result.win_rate < 0.35:
        issues.append("- 胜率偏低，可能影响心理承受。")
    if result.profit_factor < 1.5:
        issues.append("- 盈亏比低于 1.5，盈利空间有限。")
    if result.total_trades < 5:
        issues.append("- 交易次数过少，统计意义不足。")
    if not issues:
        issues.append("- 暂无明显问题。")

    md = f"""# NEMT Trader Lite 回测报告

## 基本信息
- 交易对: BTCUSDT
- 周期: 1h
- 数据数量: {len(df)} 条
- 初始资金: {result.initial_capital:.2f} USDT

## 策略规则
- 策略名称: sma_dci_baseline
- 入场条件: close > SMA_20, SMA_20 > SMA_60, DCI > 0.60
- 离场条件: close < SMA_20 或 DCI < 0.50
- 止损: 6%
- 仓位: 30%

## 回测结果
- 最终资金: {result.final_capital:.2f} USDT
- 总收益率: {result.total_return:.2%}
- 最大回撤: {result.max_drawdown:.2%}
- 胜率: {result.win_rate:.2%}
- 盈亏比: {result.profit_factor:.2f}
- 交易次数: {result.total_trades}
- 最大连续亏损次数: {result.max_consecutive_losses}

## 风险判断
策略是否值得进入模拟盘: {risk_judgment}

需要注意的问题:
{os.linesep.join(issues)}

## 下一步实验
1. 调整 SMA 快慢均线参数
2. 调整 DCI 入场/离场阈值
3. 加入成交量过滤
4. 加入波动率过滤
5. 测试不同的持仓周期
6. 加入 ATR 动态止损
"""

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"[report] 报告已保存到 {report_path}")
