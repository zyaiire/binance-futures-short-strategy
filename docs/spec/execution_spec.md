# 执行流程规格

## 回测流程
1. 从 `ContractsRepository` 读取合约清单。
2. `DataLoader` 为每个合约加载缓存行情与费率数据。
3. `BacktestEngine` 执行单币种回测并生成交易记录。
4. `BacktestAnalyzer` 聚合统计并导出 `full_backtest_results.csv`。

## 信号流程
1. 读取合约清单。
2. 复用 `DataLoader` 加载最新缓存数据。
3. `SignalScanner` 按入场规则判断是否触发信号。
4. 输出统一信号字典并可选发送通知。

## 参数优化流程
1. 根据参数网格生成组合。
2. 每组参数执行回测。
3. 汇总指标并导出 CSV。

## 配置流程
1. 从 `src/short_strategy/config/strategy.yaml` 读取默认值。
2. 使用环境变量覆盖（`STRATEGY_*`、`BINANCE_*`、`LOGGING_*`）。
3. 转换为 `BacktestConfig` 供服务层使用。

## 时间约束
- 核心服务允许注入 `now` 用于可重复测试。
- CLI 层默认使用当前系统时间。
