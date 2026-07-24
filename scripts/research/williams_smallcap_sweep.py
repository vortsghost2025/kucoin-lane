#!/usr/bin/env python3
"""
Focused Williams %R sweep on small-cap futures pairs (HUSDTM, PEPEUSDTM).

Sweeps:
  - W%R lookback: 10–20
  - Oversold threshold: -75, -80, -85, -90
  - Overbought threshold: -15, -20, -25
  - Long + Short both enabled

Fixed params:
  - 3x leverage
  - 5% risk per trade
  - 1.5% stop-loss
  - 1:2 risk-reward (3% TP)
  - Futures taker fee (0.06%)
  - Bear-only shorting
  - No trailing / breakeven (keep it simple)
"""
from __future__ import annotations
import csv, json, math, sys, time
from dataclasses import dataclass, asdict
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np

# Paths
DATA_DIR = Path("data")
OUT_DIR = Path("docs/research")
DATA_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Fixed params
LEVERAGE = 3
RISK_PCT = 0.05       # 5% risk per trade
SL_PCT = 1.5          # 1.5% stop-loss
RR = 2.0              # 1:2 -> 3% take profit
FEE_PCT = 0.0006      # futures taker
MAINT_MARGIN = 0.004  # KuCoin tier 1
START_EQUITY = 1000.0
MIN_TRADES = 4
ASSET_MULTIPLIER = 0.80
CONFIDENCE_FLOOR = 0.6
MICRO_THRESHOLD = 200.0
MIN_NOTIONAL = 1.0
FUNDING_RATE_DAILY = 0.0003
REGIME_SHORT_MODE = "bear_only"


def load_csv(path: Path) -> dict[str, np.ndarray]:
    rows = list(csv.DictReader(path.open()))
    return {
        "ts": np.array([int(r["timestamp"]) for r in rows], dtype=np.int64),
        "open": np.array([float(r["open"]) for r in rows]),
        "high": np.array([float(r["high"]) for r in rows]),
        "low": np.array([float(r["low"]) for r in rows]),
        "close": np.array([float(r["close"]) for r in rows]),
        "volume": np.array([float(r["volume"]) for r in rows]),
    }


def ema(arr: np.ndarray, period: int) -> np.ndarray:
    alpha = 2.0 / (period + 1)
    out = np.empty_like(arr)
    out[0] = arr[0]
    for i in range(1, len(arr)):
        out[i] = alpha * arr[i] + (1 - alpha) * out[i - 1]
    return out


def williams_pct_r(high, low, close, period):
    n = len(close); out = np.empty(n)
    for i in range(period - 1, n):
        hh = high[i-period+1:i+1].max(); ll = low[i-period+1:i+1].min()
        out[i] = (hh - close[i]) / (hh - ll) * -100.0 if hh != ll else -50.0
    out[:period-1] = -50.0
    return out


def ema_slope(ema_arr, lookback=20):
    n = len(ema_arr); slope = np.zeros(n)
    x = np.arange(lookback, dtype=float); x_mean = x.mean()
    x_var = ((x - x_mean) ** 2).sum()
    for i in range(lookback - 1, n):
        y = ema_arr[i-lookback+1:i+1]; y_mean = y.mean()
        slope[i] = ((x - x_mean) * (y - y_mean)).sum() / x_var if x_var > 0 else 0.0
    return slope


def classify_regime(close, ema200):
    slope = ema_slope(ema200, 20)
    regime = np.zeros(len(close), dtype=np.int8)
    regime[(close > ema200) & (slope > 0)] = 1
    regime[(close < ema200) & (slope < 0)] = -1
    return regime


@dataclass
class Result:
    symbol: str
    wr_period: int
    oversold: float
    overbought: float
    trades: int
    wins: int
    win_rate: float
    net_return_pct: float
    max_drawdown_pct: float
    profit_factor: float
    avg_win_pct: float
    avg_loss_pct: float
    sharpe_like: float
    long_trades: int
    short_trades: int
    long_pnl_pct: float
    short_pnl_pct: float
    liquidations: int
    bull_pnl_pct: float
    bear_pnl_pct: float
    range_pnl_pct: float
    days: float


def simulate(bars, buy, sell, regime, warmup):
    high = bars["high"]; low = bars["low"]; close = bars["close"]
    n = len(close)
    equity = START_EQUITY
    peak_equity = START_EQUITY
    max_dd = 0.0
    trade_returns = []
    win_flags = []

    regime_pnl = {1: 0.0, -1: 0.0, 0: 0.0}
    regime_trades = {1: 0, -1: 0, 0: 0}
    long_trades = 0; short_trades = 0; long_pnl = 0.0; short_pnl = 0.0
    liq_count = 0

    in_pos = False; pos_side = "long"
    entry_price = 0.0; qty = 0.0; stop = 0.0; take = 0.0
    entry_bar = 0; entry_regime = 0

    for i in range(warmup, n):
        h, l, c = high[i], low[i], close[i]
        cur_regime = int(regime[i])
        can_short = cur_regime == -1  # bear-only short

        if in_pos:
            if pos_side == "long":
                liq_price = entry_price * (1.0 - (1.0 / LEVERAGE - MAINT_MARGIN))
                exit_p = None
                if LEVERAGE > 1 and l <= liq_price:
                    exit_p = liq_price
                    liq_count += 1
                elif l <= stop:
                    exit_p = stop
                elif h >= take:
                    exit_p = take
                elif sell[i]:
                    exit_p = c
            else:
                liq_price = entry_price * (1.0 + (1.0 / LEVERAGE - MAINT_MARGIN))
                exit_p = None
                if LEVERAGE > 1 and h >= liq_price:
                    exit_p = liq_price
                    liq_count += 1
                elif h >= stop:
                    exit_p = stop
                elif l <= take:
                    exit_p = take
                elif sell[i]:
                    exit_p = c

            if exit_p is not None:
                gross_ret = (exit_p - entry_price) / entry_price if pos_side == "long" else (entry_price - exit_p) / entry_price
                net_ret = gross_ret - 2 * FEE_PCT
                if exit_p == liq_price:
                    net_ret = max(net_ret, -1.0 / LEVERAGE)
                pnl = qty * entry_price * net_ret
                equity += pnl
                lev_ret = net_ret * 100.0 * LEVERAGE
                trade_returns.append(lev_ret)
                win_flags.append(pnl > 0)
                regime_pnl[entry_regime] += lev_ret
                regime_trades[entry_regime] += 1
                if pos_side == "long":
                    long_trades += 1; long_pnl += lev_ret
                else:
                    short_trades += 1; short_pnl += lev_ret
                in_pos = False; qty = 0.0
                peak_equity = max(peak_equity, equity)
                dd = (peak_equity - equity) / peak_equity * 100.0
                max_dd = max(max_dd, dd)

        if not in_pos and buy[i]:
            pos_side = "short" if can_short else "long"
            risk_dollars = equity * RISK_PCT
            if equity >= MICRO_THRESHOLD:
                risk_dollars *= CONFIDENCE_FLOOR
            risk_per_unit = c * (SL_PCT / 100.0)
            if risk_per_unit <= 0: continue
            raw_qty = risk_dollars / risk_per_unit * ASSET_MULTIPLIER
            notional = raw_qty * c
            if notional < MIN_NOTIONAL: continue
            max_notional = equity * LEVERAGE * 0.95
            if notional > max_notional:
                raw_qty = max_notional / c
                notional = max_notional
            margin_needed = notional / LEVERAGE
            if margin_needed > equity * 0.95:
                raw_qty = (equity * 0.95 * LEVERAGE) / c
                notional = raw_qty * c
            if raw_qty * c < MIN_NOTIONAL: continue
            in_pos = True
            entry_price = c
            qty = raw_qty
            if pos_side == "long":
                stop = entry_price * (1.0 - SL_PCT / 100.0)
                take = entry_price * (1.0 + (SL_PCT * RR) / 100.0)
            else:
                stop = entry_price * (1.0 + SL_PCT / 100.0)
                take = entry_price * (1.0 - (SL_PCT * RR) / 100.0)
            entry_bar = i
            entry_regime = cur_regime

    if in_pos:
        c = close[-1]
        gross_ret = (c - entry_price) / entry_price if pos_side == "long" else (entry_price - c) / entry_price
        net_ret = gross_ret - 2 * FEE_PCT
        pnl = qty * entry_price * net_ret
        equity += pnl
        lev_ret = net_ret * 100.0 * LEVERAGE
        trade_returns.append(lev_ret)
        win_flags.append(pnl > 0)

    n_trades = len(trade_returns)
    n_wins = sum(win_flags)
    wr = n_wins / n_trades if n_trades else 0.0
    net_ret_pct = (equity / START_EQUITY - 1.0) * 100.0

    if trade_returns:
        wins_arr = np.array([r for r in trade_returns if r > 0])
        losses_arr = np.array([r for r in trade_returns if r <= 0])
        gw = wins_arr.sum() if wins_arr.size else 0.0
        gl = -losses_arr.sum() if losses_arr.size else 0.0
        pf = gw / gl if gl > 0 else (float("inf") if gw > 0 else 0.0)
        aw = wins_arr.mean() if wins_arr.size else 0.0
        al = losses_arr.mean() if losses_arr.size else 0.0
        mu = float(np.mean(trade_returns))
        sd = float(np.std(trade_returns)) or 1e-9
        sharpe = (mu / sd) * math.sqrt(max(n_trades, 1))
    else:
        pf = 0.0; aw = 0.0; al = 0.0; sharpe = 0.0

    return Result(
        symbol="", wr_period=0, oversold=0, overbought=0,
        trades=n_trades, wins=n_wins, win_rate=wr,
        net_return_pct=net_ret_pct, max_drawdown_pct=max_dd,
        profit_factor=pf, avg_win_pct=aw, avg_loss_pct=al,
        sharpe_like=sharpe,
        long_trades=long_trades, short_trades=short_trades,
        long_pnl_pct=long_pnl, short_pnl_pct=short_pnl,
        liquidations=liq_count,
        bull_pnl_pct=regime_pnl[1], bear_pnl_pct=regime_pnl[-1],
        range_pnl_pct=regime_pnl[0], days=0.0,
    )


def sweeep(symbol: str, csv_path: Path) -> list[Result]:
    bars = load_csv(csv_path)
    n = len(bars["close"])
    days = (bars["ts"][-1] - bars["ts"][0]) / 86400000.0
    close = bars["close"]
    high = bars["high"]
    low = bars["low"]
    ema50 = ema(close, 50)
    regime = classify_regime(close, ema50)

    results = []
    total = len(range(10, 21)) * len([-75, -80, -85, -90]) * len([-15, -20, -25])
    t0 = time.time()
    idx = 0

    for period, oversold, overbought in product(
        range(10, 21),           # W%R lookback
        [-75, -80, -85, -90],    # oversold threshold
        [-15, -20, -25],         # overbought threshold
    ):
        idx += 1
        wr = williams_pct_r(high, low, close, period)
        prev = np.empty_like(wr); prev[0] = wr[0]; prev[1:] = wr[:-1]
        buy = (prev < oversold) & (wr >= oversold)
        sell = (prev > overbought) & (wr <= overbought)
        warmup = max(period, 50) + 1

        r = simulate(bars, buy, sell, regime, warmup)
        r.symbol = symbol
        r.wr_period = period
        r.oversold = oversold
        r.overbought = overbought
        r.days = days
        results.append(r)

        if idx % 20 == 0:
            elapsed = time.time() - t0
            print(f"  {symbol}: {idx}/{total} ({elapsed:.0f}s)", file=sys.stderr)

    return results


def print_report(results: list[Result], symbol: str):
    total = len(results)
    qualified = [r for r in results if r.trades >= MIN_TRADES]
    n_profit = sum(1 for r in qualified if r.net_return_pct > 0)
    pct_profit = n_profit / len(qualified) * 100 if qualified else 0.0
    best_by_net = max(qualified, key=lambda r: r.net_return_pct) if qualified else None
    best_by_sharpe = max(qualified, key=lambda r: r.sharpe_like) if qualified else None

    print(f"\n{'='*70}")
    print(f"WILLIAMS %R SWEEP: {symbol}")
    print(f"{'='*70}")
    print(f"Data: {qualified[0].days:.0f} days" if qualified else "Data: N/A")
    print(f"Total configs: {total}")
    print(f"Qualified (>= {MIN_TRADES} trades): {len(qualified)}")
    print(f"Profitable (net > 0): {n_profit}/{len(qualified)} ({pct_profit:.1f}%)")
    print()

    # Summary stats across all qualified configs
    net_rets = [r.net_return_pct for r in qualified]
    print(f"Net return across qualified: {np.mean(net_rets):+.1f}% avg, {np.median(net_rets):+.1f}% median, {min(net_rets):+.1f}% min, {max(net_rets):+.1f}% max")
    wrs = [r.win_rate for r in qualified]
    print(f"Win rate across qualified: {np.mean(wrs)*100:.1f}% avg, {np.median(wrs)*100:.1f}% median")
    dds = [r.max_drawdown_pct for r in qualified]
    print(f"Max DD across qualified: {np.mean(dds):.1f}% avg, {min(dds):.1f}% min")
    print()

    # Best by net return
    if best_by_net:
        print(f"--- Best config by NET RETURN ---")
        print(f"  W%R({best_by_net.wr_period}) OB={best_by_net.oversold} OS={best_by_net.overbought}")
        print(f"  Net: {best_by_net.net_return_pct:+.1f}%  WR: {best_by_net.win_rate*100:.1f}%  Trades: {best_by_net.trades}")
        print(f"  MaxDD: {best_by_net.max_drawdown_pct:.1f}%  PF: {best_by_net.profit_factor:.2f}")
        print(f"  Long: {best_by_net.long_trades}t ({best_by_net.long_pnl_pct:+.1f}%)  Short: {best_by_net.short_trades}t ({best_by_net.short_pnl_pct:+.1f}%)")
        print(f"  Liq: {best_by_net.liquidations}  Sharpe-like: {best_by_net.sharpe_like:.2f}")

    if best_by_sharpe and best_by_sharpe != best_by_net:
        print(f"\n--- Best config by SHARPE ---")
        print(f"  W%R({best_by_sharpe.wr_period}) OB={best_by_sharpe.oversold} OS={best_by_sharpe.overbought}")
        print(f"  Net: {best_by_sharpe.net_return_pct:+.1f}%  WR: {best_by_sharpe.win_rate*100:.1f}%  Trades: {best_by_sharpe.trades}")
        print(f"  MaxDD: {best_by_sharpe.max_drawdown_pct:.1f}%  PF: {best_by_sharpe.profit_factor:.2f}")
        print(f"  Sharpe-like: {best_by_sharpe.sharpe_like:.2f}")

    # Best after realistic fees
    print(f"\n--- AFTER FEES (0.06% taker) breakdown ---")
    for r in sorted(qualified, key=lambda x: x.net_return_pct, reverse=True)[:5]:
        label = "***" if r.net_return_pct > 0 else ""
        print(f"  {label} W%R({r.wr_period}) OB={r.oversold} OS={r.overbought}: Net={r.net_return_pct:+.1f}%  WR={r.win_rate*100:.1f}%  Trades={r.trades}  DD={r.max_drawdown_pct:.1f}%  PF={r.profit_factor:.2f}")

    # Total liquidations
    total_liq = sum(r.liquidations for r in qualified)
    print(f"\nTotal liquidations across all configs: {total_liq}")
    print()


def save_json(results: list[Result], symbol: str):
    path = OUT_DIR / f"williams_sweep_{symbol.lower().replace('usdtm','')}.json"
    def _scrub(v):
        if isinstance(v, np.generic): v = v.item()
        if isinstance(v, float):
            if math.isnan(v) or math.isinf(v): return None
        return v
    payload = {
        "symbol": symbol, "n_configs": len(results),
        "leverage": LEVERAGE, "risk_pct": RISK_PCT, "sl_pct": SL_PCT,
        "rr": RR, "fee_pct": FEE_PCT,
        "results": [{k: _scrub(v) for k, v in asdict(r).items()} for r in results],
    }
    with path.open("w") as f:
        json.dump(payload, f, indent=2)
    print(f"Saved: {path}")


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", nargs="+", help="symbol:path pairs", default=[])
    args = ap.parse_args()

    if args.pairs:
        pairs = []
        for p in args.pairs:
            if ":" in p:
                sym, path = p.split(":", 1)
                pairs.append((sym, Path(path)))
            else:
                pairs.append((p.upper(), DATA_DIR / f"{p.lower()}_usdt_1d.csv"))
    else:
        pairs = [
            ("ETHUSDTM", DATA_DIR / "eth_usdt_1d.csv"),
            ("SOLUSDTM", DATA_DIR / "sol_usdt_1d.csv"),
            ("BNBUSDTM", DATA_DIR / "bnb_usdt_1d.csv"),
            ("XRPUSDTM", DATA_DIR / "xrp_usdt_1d.csv"),
            ("DOGEUSDTM", DATA_DIR / "doge_usdt_1d.csv"),
        ]

    all_results = {}
    for symbol, csv_path in pairs:
        if not csv_path.exists():
            print(f"SKIP: {csv_path} not found")
            continue
        print(f"\nSweeping {symbol}...", file=sys.stderr)
        results = sweeep(symbol, csv_path)
        all_results[symbol] = results
        print_report(results, symbol)
        save_json(results, symbol)

    # Cross-pair comparison
    print(f"\n{'='*70}")
    print("CROSS-PAIR COMPARISON (same params)")
    print(f"{'='*70}")
    print(f"{'Pair':<12} {'Profit%':>8} {'Best Net':>10} {'Best WR':>8} {'Trades':>7} {'Best DD':>8} {'Avg DD':>8} {'PF':>6} {'Liq':>5}")
    print("-"*72)
    for symbol in [p[0] for p in pairs]:
        if symbol not in all_results: continue
        q = [r for r in all_results[symbol] if r.trades >= MIN_TRADES]
        if not q: continue
        n_prof = sum(1 for r in q if r.net_return_pct > 0)
        pct = n_prof / len(q) * 100
        best = max(q, key=lambda r: r.net_return_pct)
        avg_dd = np.mean([r.max_drawdown_pct for r in q])
        liq = sum(r.liquidations for r in q)
        print(f"{symbol:<12} {pct:>7.1f}% {best.net_return_pct:>+9.1f}% {best.win_rate*100:>7.1f}% {best.trades:>6} {best.max_drawdown_pct:>7.1f}% {avg_dd:>7.1f}% {best.profit_factor:>5.2f} {liq:>4}")


if __name__ == "__main__":
    main()
