---
name: quant-risk-bt
description: Quantitative trading risk and backtesting skill — strategy development checklist, risk management rules (Kelly, position sizing, drawdown limits), backtesting validation (no look-ahead, no survivorship bias, walk-forward, Monte Carlo), and Python strategy templates. Use when the user asks about strategy development, backtesting, risk management, position sizing, Kelly criterion, drawdown, or quant trading code. Not for YouTube channel operations (see quant-algo-auto Section A / yt-vid).
---

# Quantitative Trading Risk & Backtesting

Strategy development, risk management, and backtesting validation for quantitative trading.

## When to Use

- Strategy development (hypothesis, universe, entry/exit, sizing)
- Risk management (position sizing, drawdown limits, Kelly, correlation)
- Backtesting validation (bias checks, Monte Carlo, walk-forward)
- Code templates (Python strategy skeleton)

## Core Principle

**Never present backtested returns as guaranteed future performance.** Always disclose limitations (overfitting, survivorship bias, look-ahead). Paper trade before live; start small.

## Strategy Development Checklist

1. Define hypothesis (what edge, why does it exist)
2. Select universe (assets, time frame, frequency)
3. Define entry/exit rules (precise, no ambiguity)
4. Define position sizing (Kelly, fixed fractional, volatility targeting)
5. Backtest with realistic costs (commissions, slippage, market impact)
6. Out-of-sample test (walk-forward or held-out period)
7. Monte Carlo simulation (drawdown distribution)
8. Paper trade (live but no real money)
9. Live trade (small size, monitor)

## Risk Management Rules

### Position Sizing
- **Max position size**: never exceed 5% of portfolio per trade
- **Kelly fraction**: use 1/4 or 1/2 Kelly, never full Kelly
- **Volatility targeting**: size positions so portfolio vol = target vol
- **Fixed fractional**: risk X% of portfolio per trade (1-2% typical)

### Drawdown Limits
- **Max drawdown**: stop trading if drawdown exceeds 20%
- **Daily loss limit**: stop if daily loss exceeds 2-3% of portfolio
- **Weekly loss limit**: stop if weekly loss exceeds 5-7% of portfolio

### Leverage
- **Max leverage**: 2x for retail, document margin requirements
- **Margin call buffer**: keep 50%+ margin free

### Correlation
- **Max correlation**: no two positions with correlation > 0.7
- **Sector limit**: max 20% in any single sector
- **Asset class limit**: max 50% in any single asset class

### Stop Loss
- **Always define before entry**: never enter without a stop
- **Never move stop against you**: only move to lock profits
- **Stop types**: fixed %, ATR-based, trailing, time-based

### Kelly Criterion
```
f* = (bp - q) / b
where:
  b = odds received on the wager (net odds)
  p = probability of winning
  q = probability of losing (1-p)

Use fractional Kelly: f = Kelly_fraction * f*
  1/4 Kelly: conservative, lower variance
  1/2 Kelly: moderate
  Full Kelly: aggressive, high variance (not recommended for retail)
```

### Risk Metrics
| Metric | Formula | Target |
|--------|---------|--------|
| Sharpe Ratio | (Rp - Rf) / σp | > 1.0 |
| Sortino Ratio | (Rp - Rf) / σd | > 1.5 |
| Calmar Ratio | Rp / MaxDD | > 1.0 |
| Max Drawdown | (Peak - Trough) / Peak | < 20% |
| Win Rate | Wins / Total | 40-60% |
| Profit Factor | Gross Profit / Gross Loss | > 1.5 |
| Recovery Factor | Net Profit / Max DD | > 2.0 |

## Backtesting Checklist

- [ ] No look-ahead bias (use only data available at decision time)
- [ ] No survivorship bias (include delisted stocks)
- [ ] Realistic transaction costs (commissions + slippage)
- [ ] Out-of-sample period (at least 30% of data)
- [ ] Walk-forward optimization (not just in-sample)
- [ ] Monte Carlo simulation (1000+ paths)
- [ ] Parameter sensitivity (does it work across params?)
- [ ] Market regime coverage (bull, bear, sideways)
- [ ] Liquidity check (can you actually trade this size?)

### Red Flags
- In-sample Sharpe > 3.0 (likely overfit)
- Win rate > 80% (likely overfit or survivorship bias)
- Max drawdown < 5% (unrealistic)
- Parameter count > 5 (overfit risk)
- No transaction costs modeled
- Single market regime tested
- Look-ahead bias in signals

## Code Templates

See `scripts/strategy_template.py` for a Python strategy skeleton (vectorbt).

### Python Stack
- **pandas, numpy** — data manipulation
- **vectorbt** — fast vectorized backtesting
- **backtrader** — event-driven backtesting
- **zipline** — institutional-grade
- **quantstats** — performance analytics
- **yfinance** — data fetching

## Trading Concepts

- **Alpha vs Beta**: excess return vs market return
- **Sharpe/Sortino/Calmar ratios**: risk-adjusted performance
- **Max Drawdown**: peak-to-trough decline
- **Kelly Criterion**: optimal bet sizing (f* = (bp - q) / b)
- **Walk-Forward Optimization**: train on past, test on future, roll forward
- **Overfitting**: curve-fitting to historical data, fails on new data
- **Transaction costs**: commissions, slippage, market impact
- **Survivorship bias**: only surviving stocks in historical data
- **Look-ahead bias**: using future data in backtest

## External Trust Anchors
- **Freqtrade**: external framework, install via pip
- **QuantConnect/LEAN**: external platform
- **Python libraries**: vectorbt, backtrader, etc. (pip install)

## Guardrails
1. Never present backtested returns as guaranteed future performance.
2. Always disclose limitations (overfitting, survivorship bias, look-ahead).
3. Never recommend specific stocks/securities as investment advice.
4. Always include risk disclaimers.
5. Paper trade before live trading; start small.
6. Never exceed 5% of portfolio per trade.
7. Never use full Kelly (use 1/4 or 1/2).
8. Never move stop loss against you.

## References
- `references/backtest-checklist.md` — validation checklist
- `references/risk-rules.md` — risk management rules
- `scripts/strategy_template.py` — Python strategy skeleton
