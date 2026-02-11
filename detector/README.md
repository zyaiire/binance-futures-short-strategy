# 交易信号检测说明

`detector/` 目录用于信号检测相关入口，当前为兼容层；核心实现已迁移到 `src/short_strategy/services/`。

## 功能
- 扫描新币是否满足做空入场条件
- 去重通知（避免短时间重复提醒）
- 支持单次检测与定时检测
- 支持 macOS 系统通知

## 前置准备
1. 安装依赖：
```bash
uv sync
```
2. 准备数据：
```bash
uv run python get_binance_new_contracts.py
uv run python fetch_all_data.py
```

## 使用方式

### 1. 检查可检测币种
```bash
uv run python detector/check_ready_symbols.py --days 3
```

### 2. 单次检测（推荐）
```bash
uv run python detector/monitor_signals.py --once --verbose
```

### 3. 定时检测
```bash
uv run python detector/monitor_signals.py --interval 60
```

## 历史记录
去重历史默认写入：`detector/signal_history.json`。
如需重置，删除该文件后重新运行检测。

## 注意事项
- 首次通知可能触发 macOS 权限弹窗，请允许。
- 若缓存数据缺失，先执行 `uv run python fetch_all_data.py`。
