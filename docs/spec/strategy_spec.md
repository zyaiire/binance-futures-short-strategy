# 策略规则规格

## 入场规则（必须同时满足）
1. 上线天数满足：`days_since_listing >= DAYS_AFTER_LISTING`
2. 价格满足：`current_price >= LOOKBACK_DAYS窗口内high的PRICE_PERCENTILE分位`
3. 费率满足：`最近一条 fundingRate > MIN_FUNDING_RATE`

## 出场规则（按顺序匹配）
1. `pnl_pct >= TAKE_PROFIT_PCT` → `止盈`
2. `pnl_pct <= -STOP_LOSS_PCT` → `止损`
3. `holding_days >= MAX_HOLDING_DAYS` → `超时`

## 盈亏计算
- `pnl_pct = (entry_price - exit_price) / entry_price * 100`

## 强制平仓
- 若遍历结束仍有持仓，按最后一根K线价格以 `超时` 平仓。
