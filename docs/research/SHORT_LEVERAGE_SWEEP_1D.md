# Short + Leverage Mega Sweep — 5-Year BTC/USDT Daily

- **Data**: `data/btc_usdt_1d.csv` (1824.0 days, ~5 years)
- **Start equity**: $110.00
- **Leverages tested**: 1,2,3,5
- **Short modes**: False,True
- **Fee modes**: futures_taker
- **Total combos**: 108,000
- **Qualified (>=8 trades)**: 77,760
- **Profitable (net > 0)**: 67,971 (87.4%)

## 1. Executive Summary: Leverage × Short × Fee

| Leverage | Short | Fee Mode | Combos | Profitable | Profit% | Best Net% | Avg Net% | Avg MaxDD% | Liquidations |
|:--------:|:-----:|:--------:|-------:|:----------:|:-------:|:--------:|:--------:|:----------:|:------------:|
| 1x | no | futures_taker | 9,720 | 8,625 | 88.7 | +70.3 | +8.7 | 4.7 | 0 |
| 1x | YES | futures_taker | 9,720 | 8,373 | 86.1 | +127.7 | +11.4 | 4.1 | 0 |
| 2x | no | futures_taker | 9,720 | 8,628 | 88.8 | +149.5 | +12.0 | 5.3 | 0 |
| 2x | YES | futures_taker | 9,720 | 8,373 | 86.1 | +326.1 | +15.5 | 4.8 | 0 |
| 3x | no | futures_taker | 9,720 | 8,628 | 88.8 | +197.9 | +13.3 | 5.4 | 0 |
| 3x | YES | futures_taker | 9,720 | 8,373 | 86.1 | +392.6 | +16.9 | 4.9 | 0 |
| 5x | no | futures_taker | 9,720 | 8,598 | 88.5 | +197.9 | +13.2 | 5.4 | 45 |
| 5x | YES | futures_taker | 9,720 | 8,373 | 86.1 | +392.6 | +16.9 | 4.9 | 0 |

## 2. Short vs Long-Only Comparison (same params)

For each (strategy, risk, SL, leverage, fee), compare allow_short=False vs True:

| Metric | Long-Only | Short Enabled | Delta |
|--------|:---------:|:-------------:|:-----:|
| Avg Net% | +11.8 | +15.2 | +3.4 |
| Best Net% | +197.9 | +392.6 | +194.7 |
| Avg Win Rate | 42.7% | 43.5% | +0.8% |
| Avg MaxDD% | 5.2 | 4.7 | -0.5 |
| Total Liquidations | 45 | 0 | -45 |

## 3. Per-Leverage Breakdown

| Leverage | Combos | Profitable | Profit% | Best Net% | Worst Net% | Avg Net% | Avg MaxDD% | Avg Liquidations |
|:--------:|-------:|:----------:|:-------:|:---------:|:----------:|:--------:|:----------:|:----------------:|
| 1x | 19,440 | 16,998 | 87.4 | +127.7 | -22.9 | +10.1 | 4.4 | 0.00 |
| 2x | 19,440 | 17,001 | 87.5 | +326.1 | -22.8 | +13.8 | 5.1 | 0.00 |
| 3x | 19,440 | 17,001 | 87.5 | +392.6 | -22.8 | +15.1 | 5.2 | 0.00 |
| 5x | 19,440 | 16,971 | 87.3 | +392.6 | -22.8 | +15.1 | 5.2 | 0.00 |

## 4. Regime Analysis with Shorts

### LONG-ONLY

| Strategy | Bull Avg PnL/trade | Bear Avg PnL/trade | Range Avg PnL/trade | Short Trades | Short PnL% | Long PnL% |
|----------|:------------------:|:------------------:|:-------------------:|:------------:|:----------:|:----------:|
| rsi | +1.612 | +0.855 | -0.889 | 0 | +0.0 | +493378.6 |
| supertrend | +2.213 | +1.379 | +0.666 | 0 | +0.0 | +248176.2 |
| vol_breakout | +1.381 | +2.295 | -0.375 | 0 | +0.0 | +983893.7 |
| williams | +0.963 | -0.535 | +0.776 | 0 | +0.0 | +10365.5 |

### SHORT ENABLED

| Strategy | Bull Avg PnL/trade | Bear Avg PnL/trade | Range Avg PnL/trade | Short Trades | Short PnL% | Long PnL% |
|----------|:------------------:|:------------------:|:-------------------:|:------------:|:----------:|:----------:|
| rsi | +1.612 | +3.454 | -0.889 | 348,840 | +1204853.9 | +195196.1 |
| supertrend | +2.213 | -0.497 | +0.666 | 53,280 | -26493.2 | +174678.6 |
| vol_breakout | +1.381 | +0.085 | -0.375 | 184,680 | +15700.9 | +557606.1 |
| williams | +0.963 | +3.382 | +0.776 | 36,720 | +124203.8 | +29625.9 |

## 5. Liquidation Analysis

| Leverage | Combos w/ Liquidations | Avg Liquidations | Max Liquidations | Avg Net% (w/ liq) | Avg Net% (no liq) |
|:--------:|:---------------------:|:----------------:|:----------------:|:-----------------:|:-----------------:|
| 1x | 0 | 0.00 | 0 | +0.0 | +10.1 |
| 2x | 0 | 0.00 | 0 | +0.0 | +13.8 |
| 3x | 0 | 0.00 | 0 | +0.0 | +15.1 |
| 5x | 45 | 0.00 | 1 | -4.5 | +15.1 |

## 6. Top 20 Overall Configs

| # | Strategy | Lev | Short | Fee | Risk% | SL% | R:R | Trades | WR | Net% | MaxDD% | PF | Liq | L/S PnL | Bull/Bear/Range |
|---|----------|:---:|:-----:|:---:|------:|----:|----:|-------:|---:|-----:|-------:|---:|:---:|:-------:|:--------------:|
| 1 | williams | 3x | Y | futures_taker | 5.00 | 1.5 | 1.5 | 97 | 53% | +392.6 | 10.9 | 3.08 | 0 | +82/+188 | 34/51/12 |
| 2 | williams | 3x | Y | futures_taker | 5.00 | 1.5 | 2.0 | 97 | 53% | +392.6 | 10.9 | 3.08 | 0 | +82/+188 | 34/51/12 |
| 3 | williams | 3x | Y | futures_taker | 5.00 | 1.5 | 3.0 | 97 | 53% | +392.6 | 10.9 | 3.08 | 0 | +82/+188 | 34/51/12 |
| 4 | williams | 5x | Y | futures_taker | 5.00 | 1.5 | 1.5 | 97 | 53% | +392.6 | 10.9 | 3.08 | 0 | +137/+314 | 34/51/12 |
| 5 | williams | 5x | Y | futures_taker | 5.00 | 1.5 | 2.0 | 97 | 53% | +392.6 | 10.9 | 3.08 | 0 | +137/+314 | 34/51/12 |
| 6 | williams | 5x | Y | futures_taker | 5.00 | 1.5 | 3.0 | 97 | 53% | +392.6 | 10.9 | 3.08 | 0 | +137/+314 | 34/51/12 |
| 7 | williams | 3x | Y | futures_taker | 5.00 | 1.5 | 1.5 | 97 | 44% | +378.0 | 11.5 | 3.01 | 0 | +80/+185 | 34/51/12 |
| 8 | williams | 3x | Y | futures_taker | 5.00 | 1.5 | 2.0 | 97 | 44% | +378.0 | 11.5 | 3.01 | 0 | +80/+185 | 34/51/12 |
| 9 | williams | 3x | Y | futures_taker | 5.00 | 1.5 | 3.0 | 97 | 44% | +378.0 | 11.5 | 3.01 | 0 | +80/+185 | 34/51/12 |
| 10 | williams | 5x | Y | futures_taker | 5.00 | 1.5 | 1.5 | 97 | 44% | +378.0 | 11.5 | 3.01 | 0 | +133/+308 | 34/51/12 |
| 11 | williams | 5x | Y | futures_taker | 5.00 | 1.5 | 2.0 | 97 | 44% | +378.0 | 11.5 | 3.01 | 0 | +133/+308 | 34/51/12 |
| 12 | williams | 5x | Y | futures_taker | 5.00 | 1.5 | 3.0 | 97 | 44% | +378.0 | 11.5 | 3.01 | 0 | +133/+308 | 34/51/12 |
| 13 | williams | 2x | Y | futures_taker | 5.00 | 1.5 | 1.5 | 97 | 53% | +326.1 | 10.9 | 3.08 | 0 | +55/+126 | 34/51/12 |
| 14 | williams | 2x | Y | futures_taker | 5.00 | 1.5 | 2.0 | 97 | 53% | +326.1 | 10.9 | 3.08 | 0 | +55/+126 | 34/51/12 |
| 15 | williams | 2x | Y | futures_taker | 5.00 | 1.5 | 3.0 | 97 | 53% | +326.1 | 10.9 | 3.08 | 0 | +55/+126 | 34/51/12 |
| 16 | williams | 2x | Y | futures_taker | 5.00 | 1.5 | 1.5 | 97 | 44% | +312.8 | 11.5 | 3.01 | 0 | +53/+123 | 34/51/12 |
| 17 | williams | 2x | Y | futures_taker | 5.00 | 1.5 | 2.0 | 97 | 44% | +312.8 | 11.5 | 3.01 | 0 | +53/+123 | 34/51/12 |
| 18 | williams | 2x | Y | futures_taker | 5.00 | 1.5 | 3.0 | 97 | 44% | +312.8 | 11.5 | 3.01 | 0 | +53/+123 | 34/51/12 |
| 19 | williams | 3x | Y | futures_taker | 5.00 | 1.5 | 1.5 | 97 | 30% | +295.1 | 14.0 | 2.74 | 0 | +66/+168 | 34/51/12 |
| 20 | williams | 3x | Y | futures_taker | 5.00 | 1.5 | 2.0 | 97 | 30% | +295.1 | 14.0 | 2.74 | 0 | +66/+168 | 34/51/12 |

## 7. Account Threshold Recommendations

Based on liquidation and drawdown analysis across leverage levels:

### 1x Leverage
- Best config: williams risk=5.00% SL=1.5%
- Net: +127.7%, MaxDD: 6.6%, Liquidations: 0
- Short trades: 51, Short PnL: +62.8%
- Recommended minimum equity: $5

### 2x Leverage
- Best config: williams risk=5.00% SL=1.5%
- Net: +326.1%, MaxDD: 10.9%, Liquidations: 0
- Short trades: 51, Short PnL: +125.6%
- Recommended minimum equity: $10

### 3x Leverage
- Best config: williams risk=5.00% SL=1.5%
- Net: +392.6%, MaxDD: 10.9%, Liquidations: 0
- Short trades: 51, Short PnL: +188.3%
- Recommended minimum equity: $15

### 5x Leverage
- Best config: williams risk=5.00% SL=1.5%
- Net: +392.6%, MaxDD: 10.9%, Liquidations: 0
- Short trades: 51, Short PnL: +313.9%
- Recommended minimum equity: $25

---

_Generated by `scripts/research/run_short_leverage_sweep.py`._
_Strategies: rsi,supertrend,vol_breakout,williams_
_Leverages: 1,2,3,5_
_Short modes: False,True_
_Fee modes: futures_taker_
_KuCoin USDT-M futures: 0.02% maker / 0.06% taker, 0.4% maint margin, avg 0.03%/day funding._
_Regime: BULL (close > EMA200 + slope > 0), BEAR (close < EMA200 + slope < 0), RANGE (else)._
_IMPORTANT: This uses REAL KuCoin 5-year OHLCV data on DAILY timeframe._
_Short positions are regime-aware: SHORT in BEAR, LONG in BULL/RANGE._
_Leverage applies to both long and short positions; liquidation checked each bar._
