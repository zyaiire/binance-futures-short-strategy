# 合约清单规格

## 目标
定义“目标年份新上线期货合约”的数据来源、字段与落盘格式。

## 输入来源
- 通过 CCXT 调用 Binance Futures `exchangeInfo` 获取可交易合约符号。
- 通过 CCXT 调用 Binance Futures `klines`（`1d`, `limit=1`）获取最早上市时间。

## 输出文件
- `binance_new_contracts_<year>.json`
- `binance_new_contracts_<year>.csv`

## 字段定义
- `symbol`：合约交易对。
- `listing_date_str`：上市时间，格式 `%Y-%m-%d %H:%M:%S`。
- 输出记录按上市时间升序排序。

## 数据验证
- 合约记录在读写时使用 pydantic 校验。

## 错误行为
- 刷新过程中发生 API 错误：抛出异常并终止。
- 读取时找不到文件：立即报错，不做静默回退。
