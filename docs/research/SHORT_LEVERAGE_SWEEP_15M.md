# Short + Leverage Mega Sweep — 5-Year BTC/USDT 15m

- **Data**: `data/btc_usdt_15m.csv` (1813.9 days, ~5 years)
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
| 3x | YES | futures_taker | 180 | 0 | 0.0 | -32.4 | -82.3 | 82.4 | 0 |

## 2. Short vs Long-Only Comparison (same params)

For each (strategy, risk, SL, leverage, fee), compare allow_short=False vs True:

| Metric | Long-Only | Short Enabled | Delta |
|--------|:---------:|:-------------:|:-----:|

## 3. Per-Leverage Breakdown

| Leverage | Combos | Profitable | Profit% | Best Net% | Worst Net% | Avg Net% | Avg MaxDD% | Avg Liquidations |
|:--------:|-------:|:----------:|:-------:|:---------:|:----------:|:--------:|:----------:|:----------------:|
| 3x | 180 | 0 | 0.0 | -32.4 | -99.7 | -82.3 | 82.4 | 0.00 |

## 4. Regime Analysis with Shorts

### LONG-ONLY

| Strategy | Bull Avg PnL/trade | Bear Avg PnL/trade | Range Avg PnL/trade | Short Trades | Short PnL% | Long PnL% |
|----------|:------------------:|:------------------:|:-------------------:|:------------:|:----------:|:----------:|

### SHORT ENABLED

| Strategy | Bull Avg PnL/trade | Bear Avg PnL/trade | Range Avg PnL/trade | Short Trades | Short PnL% | Long PnL% |
|----------|:------------------:|:------------------:|:-------------------:|:------------:|:----------:|:----------:|
| williams | -0.542 | -0.729 | -0.855 | 220,512 | -160828.3 | -142219.2 |

## 5. Liquidation Analysis

| Leverage | Combos w/ Liquidations | Avg Liquidations | Max Liquidations | Avg Net% (w/ liq) | Avg Net% (no liq) |
|:--------:|:---------------------:|:----------------:|:----------------:|:-----------------:|:-----------------:|
| 3x | 0 | 0.00 | 0 | +0.0 | -82.3 |

## 6. Top 20 Overall Configs

| # | Strategy | Lev | Short | Fee | Risk% | SL% | R:R | Trades | WR | Net% | MaxDD% | PF | Liq | L/S PnL | Bull/Bear/Range |
|---|----------|:---:|:-----:|:---:|------:|----:|----:|-------:|---:|-----:|-------:|---:|:---:|:-------:|:--------------:|
| 1 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 3.0 | 2706 | 28% | -32.4 | 32.5 | 0.57 | 0 | -707/-846 | 1236/1256/214 |
| 2 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 2.0 | 2707 | 28% | -33.8 | 33.8 | 0.55 | 0 | -767/-861 | 1237/1256/214 |
| 3 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 3.0 | 2803 | 30% | -34.8 | 34.9 | 0.54 | 0 | -736/-953 | 1272/1317/214 |
| 4 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 1.5 | 2721 | 28% | -35.1 | 35.1 | 0.53 | 0 | -826/-876 | 1244/1262/215 |
| 5 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 3.0 | 2810 | 32% | -35.1 | 35.2 | 0.54 | 0 | -735/-974 | 1272/1324/214 |
| 6 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 2.0 | 2804 | 30% | -36.1 | 36.2 | 0.52 | 0 | -798/-968 | 1273/1317/214 |
| 7 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 2.0 | 2811 | 32% | -36.5 | 36.5 | 0.52 | 0 | -797/-989 | 1273/1324/214 |
| 8 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 1.5 | 2818 | 30% | -37.4 | 37.4 | 0.51 | 0 | -855/-984 | 1280/1323/215 |
| 9 | williams | 3x | Y | futures_taker | 0.50 | 5.0 | 1.5 | 2825 | 32% | -37.7 | 37.7 | 0.50 | 0 | -854/-1004 | 1280/1330/215 |
| 10 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 3.0 | 2706 | 28% | -44.5 | 44.6 | 0.57 | 0 | -707/-846 | 1236/1256/214 |
| 11 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 2.0 | 2707 | 28% | -46.1 | 46.2 | 0.55 | 0 | -767/-861 | 1237/1256/214 |
| 12 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 3.0 | 2803 | 30% | -47.4 | 47.5 | 0.54 | 0 | -736/-953 | 1272/1317/214 |
| 13 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 1.5 | 2721 | 28% | -47.7 | 47.8 | 0.53 | 0 | -826/-876 | 1244/1262/215 |
| 14 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 3.0 | 2810 | 32% | -47.8 | 47.9 | 0.54 | 0 | -735/-974 | 1272/1324/214 |
| 15 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 2.0 | 2804 | 30% | -49.0 | 49.1 | 0.52 | 0 | -798/-968 | 1273/1317/214 |
| 16 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 2.0 | 2811 | 32% | -49.4 | 49.5 | 0.52 | 0 | -797/-989 | 1273/1324/214 |
| 17 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 1.5 | 2818 | 30% | -50.5 | 50.5 | 0.51 | 0 | -855/-984 | 1280/1323/215 |
| 18 | williams | 3x | Y | futures_taker | 0.75 | 5.0 | 1.5 | 2825 | 32% | -50.9 | 50.9 | 0.50 | 0 | -854/-1004 | 1280/1330/215 |
| 19 | williams | 3x | Y | futures_taker | 0.50 | 3.0 | 3.0 | 2793 | 28% | -52.1 | 52.1 | 0.54 | 0 | -829/-885 | 1248/1312/233 |
| 20 | williams | 3x | Y | futures_taker | 0.50 | 3.0 | 2.0 | 2805 | 28% | -54.2 | 54.2 | 0.51 | 0 | -905/-908 | 1253/1319/233 |

## 7. Account Threshold Recommendations

Based on liquidation and drawdown analysis across leverage levels:

### 3x Leverage
- Best config: williams risk=0.50% SL=5.0%
- Net: -32.4%, MaxDD: 32.5%, Liquidations: 0
- Short trades: 1256, Short PnL: -845.7%
- Recommended minimum equity: $15

---

_Generated by `scripts/research/run_short_leverage_sweep.py`._
_Strategies: williams_
_Leverages: 3_
_Short modes: True_
_Fee modes: futures_taker_
_KuCoin USDT-M futures: 0.02% maker / 0.06% taker, 0.4% maint margin, avg 0.03%/day funding._
_Regime: BULL (close > EMA200 + slope > 0), BEAR (close < EMA200 + slope < 0), RANGE (else)._
_IMPORTANT: This uses REAL KuCoin 5-year OHLCV data on 15m timeframe._
_Short positions are regime-aware: SHORT in BEAR, LONG in BULL/RANGE._
_Leverage applies to both long and short positions; liquidation checked each bar._
