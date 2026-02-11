# 行情与缓存规格

## 目标
基于 CCXT 提供 K 线与资金费率数据访问，并保证缓存命名可预测。

## 缓存命名
- K线：`data_cache/klines/{symbol}_{start}_{end}.csv`
- 费率：`data_cache/funding_rates/{symbol}_{start}_{end}.csv`
- 日期格式：`%Y%m%d`

## 读取策略
1. 优先命中“精确文件名”。
2. 若精确文件不存在，回退到同 `symbol + start` 前缀的最新缓存。
3. 若仍找不到，返回空数据或 `None`（由上层决定处理方式）。

## API 拉取
- 通过 CCXT 的 Binance Futures 公共接口拉取数据。
- 请求失败按配置重试（指数退避）。
- `fundingRate` 统一转为百分比。

## 数据验证
- K线行数据使用 pydantic 校验（时间戳、OHLCV 字段）。
- 资金费率行数据使用 pydantic 校验（`fundingTime`、`fundingRate`）。

## 数据契约
- K线至少包含：`timestamp/open/high/low/close/volume`
- 费率至少包含：`fundingTime/fundingRate`
