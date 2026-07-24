# Short + Leverage Mega Sweep — 5-Year BTC/USDT 1h

- **Data**: `data/btc_usdt_1h.csv` (1826.2 days, ~5 years)
- **Start equity**: $110.00
- **Leverages tested**: 3
- **Short modes**: True
- **Fee modes**: futures_taker
- **Total combos**: 180
- **Qualified (>=8 trades)**: 180
- **Profitable (net > 0)**: 0 (0.0%)

## 1. Executive Summary: Leverage × Short × Fee

| Leverage | Short | Fee Mode | Combos | Profitable | Profit% | Best Net% | Avg Net% | Avg MaxDD% | Liquidations |
|:--------:|:-----:|:--------:|-------:|:----------:|:-------:|:--------:|:--------:|:----------:|:------------:|
| 3x | YES | futures_taker | 180 | 0 | 0.0 | -35.9 | -82.6 | 82.6 | 0 |

## 2. Short vs Long-Only Comparison (same params)

For each (strategy, risk, SL, leverage, fee), compare allow_short=False vs True:

| Metric | Long-Only | Short Enabled | Delta |
|--------|:---------:|:-------------:|:-----:|

## 3. Per-Leverage Breakdown

| Leverage | Combos | Profitable | Profit% | Best Net% | Worst Net% | Avg Net% | Avg MaxDD% | Avg Liquidations |
|:--------:|-------:|:----------:|:-------:|:---------:|:----------:|:--------:|:----------:|:----------------:|
| 3x | 180 | 0 | 0.0 | -35.9 | -99.7 | -82.6 | 82.6 | 0.00 |

## 4. Regime Analysis with Shorts

### LONG-ONLY

| Strategy | Bull Avg PnL/trade | Bear Avg PnL/trade | Range Avg PnL/trade | Short Trades | Short PnL% | Long PnL% |
|----------|:------------------:|:------------------:|:-------------------:|:------------:|:----------:|:----------:|

### SHORT ENABLED

| Strategy | Bull Avg PnL/trade | Bear Avg PnL/trade | Range Avg PnL/trade | Short Trades | Short PnL% | Long PnL% |
|----------|:------------------:|:------------------:|:-------------------:|:------------:|:----------:|:----------:|
| williams | -0.903 | -1.206 | -1.232 | 151,541 | -182690.2 | -114219.0 |

## 5. Liquidation Analysis

| Leverage | Combos w/ Liquidations | Avg Liquidations | Max Liquidations | Avg Net% (w/ liq) | Avg Net% (no liq) |
|:--------:|:---------------------:|:----------------:|:----------------:|:-----------------:|:-----------------:|
| 3x | 0 | 0.00 | 0 | +0.0 | -82.6 |

## 6. Top 20 Overall Configs

| # | Strategy | Lev | Short | Fee | Risk% | SL% | R:R | Trades | WR | Net% | MaxDD% | PF | Liq | L/S PnL | Bull/Bear/Range |
|---|----------|:---:|:-----:|:---:|------:|----:|----:|-------:|---:|-----:|-------:|---:|:---:|:-------:|:--------------:|
| 1 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 1.5 | 1502 | 21% | -35.9 | 36.0 | 0.43 | 0 | -570/-1121 | 533/853/116 |
| 2 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 2.0 | 1502 | 21% | -35.9 | 36.0 | 0.43 | 0 | -570/-1121 | 533/853/116 |
| 3 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 3.0 | 1502 | 21% | -35.9 | 36.0 | 0.43 | 0 | -570/-1121 | 533/853/116 |
| 4 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 1.5 | 1571 | 33% | -37.9 | 38.0 | 0.41 | 0 | -609/-1198 | 545/911/115 |
| 5 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 2.0 | 1571 | 33% | -37.9 | 38.0 | 0.41 | 0 | -609/-1198 | 545/911/115 |
| 6 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 3.0 | 1571 | 33% | -37.9 | 38.0 | 0.41 | 0 | -609/-1198 | 545/911/115 |
| 7 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 1.5 | 1563 | 28% | -38.3 | 38.4 | 0.40 | 0 | -618/-1215 | 545/903/115 |
| 8 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 2.0 | 1563 | 28% | -38.3 | 38.4 | 0.40 | 0 | -618/-1215 | 545/903/115 |
| 9 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 3.0 | 1563 | 28% | -38.3 | 38.4 | 0.40 | 0 | -618/-1215 | 545/903/115 |
| 10 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 1.5 | 1502 | 21% | -48.7 | 48.8 | 0.43 | 0 | -570/-1121 | 533/853/116 |
| 11 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 2.0 | 1502 | 21% | -48.7 | 48.8 | 0.43 | 0 | -570/-1121 | 533/853/116 |
| 12 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 3.0 | 1502 | 21% | -48.7 | 48.8 | 0.43 | 0 | -570/-1121 | 533/853/116 |
| 13 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 1.5 | 1571 | 33% | -51.1 | 51.2 | 0.41 | 0 | -609/-1198 | 545/911/115 |
| 14 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 2.0 | 1571 | 33% | -51.1 | 51.2 | 0.41 | 0 | -609/-1198 | 545/911/115 |
| 15 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 3.0 | 1571 | 33% | -51.1 | 51.2 | 0.41 | 0 | -609/-1198 | 545/911/115 |
| 16 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 1.5 | 1563 | 28% | -51.6 | 51.7 | 0.40 | 0 | -618/-1215 | 545/903/115 |
| 17 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 2.0 | 1563 | 28% | -51.6 | 51.7 | 0.40 | 0 | -618/-1215 | 545/903/115 |
| 18 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 3.0 | 1563 | 28% | -51.6 | 51.7 | 0.40 | 0 | -618/-1215 | 545/903/115 |
| 19 | williams | 3x | Y | futures_taker | 0.50 | 3.0 | 1.5 | 1584 | 21% | -54.4 | 54.5 | 0.42 | 0 | -642/-1136 | 558/885/141 |
| 20 | williams | 3x | Y | futures_taker | 0.50 | 3.0 | 2.0 | 1584 | 21% | -54.5 | 54.6 | 0.42 | 0 | -650/-1136 | 558/885/141 |

## 7. Account Threshold Recommendations

Based on liquidation and drawdown analysis across leverage levels:

### 3x Leverage
- Best config: williams risk=0.50% SL=5.0%
- Net: -35.9%, MaxDD: 36.0%, Liquidations: 0
- Short trades: 853, Short PnL: -1121.4%
- Recommended minimum equity: $15

---

_Generated by `scripts/research/run_short_leverage_sweep.py`._
_Strategies: williams_
_Leverages: 3_
_Short modes: True_
_Fee modes: futures_taker_
_KuCoin USDT-M futures: 0.02% maker / 0.06% taker, 0.4% maint margin, avg 0.03%/day funding._
_Regime: BULL (close > EMA200 + slope > 0), BEAR (close < EMA200 + slope < 0), RANGE (else)._
_IMPORTANT: This uses REAL KuCoin 5-year OHLCV data on 1h timeframe._
_Short positions are regime-aware: SHORT in BEAR, LONG in BULL/RANGE._
_Leverage applies to both long and short positions; liquidation checked each bar._
