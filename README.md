# 币安期货新币做空策略回测系统

基于币安期货历史数据的策略研究项目，包含：
- 新币列表获取
- K线与资金费率缓存
- 策略回测与参数优化
- 实时信号扫描（macOS 通知）
- 回测结果可视化

## 项目现状（重构后）
当前代码已按分层架构重构，核心逻辑位于 `src/short_strategy/`，仓库根目录脚本为兼容入口（薄包装）。
Phase 1 基础设施已切换到：`ccxt`（数据获取）、`pydantic + yaml`（配置）、`pyright`（类型检查）。
Phase 2 已完成：新增统一 `DataLoader`、独立 `BacktestEngine` 与 `BacktestAnalyzer`，并将信号扫描复用同一数据加载路径。

## 快速开始

### 1. 安装依赖
```bash
uv sync
```

### 1.1 锁定依赖（推荐）
```bash
uv lock
```

### 2. 获取新币列表
```bash
uv run python get_binance_new_contracts.py
```

### 3. 下载历史数据
```bash
uv run python fetch_all_data.py
```

### 4. 运行回测
```bash
uv run python run_full_backtest.py
```

### 5. 运行信号检测
```bash
uv run python detector/check_ready_symbols.py --days 3
uv run python detector/monitor_signals.py --once --verbose
```

### 6. 生成可视化数据
```bash
uv run python generate_viz_data.py
```
然后在浏览器打开 `visualization.html`。

## 常用命令
- 参数优化：`uv run python optimize_params.py`
- 单次检测：`uv run python detector/monitor_signals.py --once`
- 定时检测：`uv run python detector/monitor_signals.py --interval 60`
- 类型检查：`uv run pyright src/`

## 配置说明
- 默认配置文件：`src/short_strategy/config/strategy.yaml`
- 环境变量覆盖前缀：
  - `STRATEGY_`（策略参数）
  - `BINANCE_`（数据与交易所参数）
  - `LOGGING_`（日志参数）
- 示例：
```bash
export STRATEGY_DAYS_AFTER_LISTING=5
export BINANCE_RATE_LIMIT_DELAY=0.2
```

## 目录结构
```text
.
├── src/short_strategy/           # 重构后的核心实现
│   ├── domain/                   # 配置与领域模型
│   ├── data/                     # 合约与行情数据访问
│   ├── backtest/                 # 回测引擎与结果分析
│   ├── strategy/                 # 入场/出场规则
│   ├── detector/                 # 信号扫描器（复用策略规则）
│   ├── services/                 # 回测/信号/优化业务编排与统一加载
│   ├── cli/                      # CLI 入口
│   └── infra/                    # 外部集成（通知等）
├── detector/                     # 信号相关兼容入口
├── data_cache/                   # K线与资金费率缓存
├── docs/spec/                    # 策略与执行规格说明
├── tests/                        # 自动化测试（pytest）
└── *.py                          # 兼容入口脚本
```

## 依赖管理
- 依赖统一维护在 `pyproject.toml`。
- 使用 `uv` 进行锁定与同步，不再维护 `requirements*.txt`。

## 测试
默认 `uv sync` 会同步 `dev` 组依赖，直接运行：
```bash
uv run pytest
```
类型检查：
```bash
uv run pyright src/
```
CI（`.github/workflows/ci.yml`）会在 PR/Push 上执行以上两步。

## 说明文档
- 回测与数据流程：`使用说明.md`
- 可视化说明：`可视化使用说明.md`
- 信号检测说明：`detector/README.md`
- 重构规格：`docs/spec/`

## 免责声明
本项目仅用于学习和研究，不构成任何投资建议。
