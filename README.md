# NEMT Trader Lite

个人量化交易研究系统 V0.1。

## 项目定位

这是一个轻量级的 BTC 历史回测工具，用于快速验证交易策略想法。
不做实盘交易，不做前端界面，不接入交易所 API 下单。

## 功能

- 从 Binance 获取 BTCUSDT 1h K 线数据
- 离线模式下自动生成模拟数据
- 计算 SMA、DCI、ATR 等技术指标
- SMA + DCI 基线策略信号生成
- 简单事件驱动回测引擎
- 风险指标：最大回撤、连续亏损
- 终端摘要 + Markdown 报告 + 资金曲线图

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
python src/main.py
```

或直接在 PyCharm 中运行 `src/main.py`。

## 输出

```
data/btc_1h.csv                    # 行情数据
output/reports/backtest_report.md  # 回测报告
output/charts/equity_curve.png     # 资金曲线图
```

## V0.1 版本限制

- 仅支持 BTCUSDT 1h
- 仅做多，不做空
- 无杠杆
- 无实盘交易
- 不含复杂机器学习
- 不含前端界面
- 默认只在历史数据上回测

## 免责声明

本项目仅供个人学习和研究使用，**不构成任何投资建议**。
数字货币交易存在极高风险，过去的表现不代表未来收益。
使用本项目的任何交易决策和后果由使用者自行承担。

## 后续计划

- 多策略对比实验
- 参数扫描 / 优化
- 更多技术指标
- 多时间周期支持
- 风险管理优化（ATR 动态止损）
- 策略组合与资金分配
