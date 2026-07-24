#!/usr/bin/env python3
"""
Daily Williams %R Paper Trading Bot

Runs the winning backtested config against live KuCoin daily data.
ALL trades are PAPER only — zero real money risk.

Winning config (from SHORT_LEVERAGE_SWEEP_1D.md):
  Strategy:  williams (14-period)
  Leverage:  3x
  Short:     enabled (bear regime only)
  Risk:      5% of equity per trade
  Stop loss: 1.5%
  R:R:       1.5 (2.25% take profit)
  Fee:       futures_taker (0.06%)
  Slippage:  3 bps per side

Usage:
    python scripts/daily_williams_paper_bot.py              # single run
    python scripts/daily_williams_paper_bot.py --continuous # every 24h
    python scripts/daily_williams_paper_bot.py --dry        # print signal, no trade
"""

import argparse
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.execution.exchange_adapter import KuCoinAdapter
from src.trading.paper_trade_ledger import PaperTradeLedger


# =========================================================================== #
# Indicators (same as run_short_leverage_sweep.py)
# =========================================================================== #

def ema(arr: np.ndarray, period: int) -> np.ndarray:
    alpha = 2.0 / (period + 1)
    out = np.empty_like(arr)
    out[0] = arr[0]
    for i in range(1, len(arr)):
        out[i] = alpha * arr[i] + (1 - alpha) * out[i - 1]
    return out


def ema_slope(ema_arr: np.ndarray, lookback: int = 20) -> np.ndarray:
    n = len(ema_arr)
    slope = np.zeros(n)
    x = np.arange(lookback, dtype=float)
    x_mean = x.mean()
    x_var = ((x - x_mean) ** 2).sum()
    for i in range(lookback - 1, n):
        y = ema_arr[i - lookback + 1 : i + 1]
        y_mean = y.mean()
        slope[i] = ((x - x_mean) * (y - y_mean)).sum() / x_var if x_var > 0 else 0.0
    return slope


def williams_pct_r(high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 14) -> np.ndarray:
    n = len(close)
    out = np.empty(n)
    for i in range(period - 1, n):
        hh = high[i - period + 1 : i + 1].max()
        ll = low[i - period + 1 : i + 1].min()
        out[i] = (hh - close[i]) / (hh - ll) * -100.0 if hh != ll else -50.0
    out[: period - 1] = -50.0
    return out


def signals_williams(pct_r: np.ndarray, oversold: float = -80, overbought: float = -20):
    prev = np.empty_like(pct_r)
    prev[0] = pct_r[0]
    prev[1:] = pct_r[:-1]
    buy = (prev < oversold) & (pct_r >= oversold)
    sell = (prev > overbought) & (pct_r <= overbought)
    return buy, sell


# =========================================================================== #
# Config
# =========================================================================== #

WINNING_CONFIG = {
    "strategy": "williams",
    "leverage": 3,
    "allow_short": True,
    "regime_short_mode": "bear_only",
    "risk_pct": 0.05,
    "stop_loss_pct": 1.5,
    "rr": 1.5,
    "fee_pct": 0.0006,
    "slippage_bps": 3.0,
    "funding_rate_daily": 0.0003,
    "min_notional": 1.0,
    "asset_multiplier": 1.0,
    "confidence_floor": 0.5,
    "micro_account_threshold": 10.0,
    "max_equity_fraction": 0.95,
}

KUCOIN_SYMBOL = "BTC-USDT"
DAILY_INTERVAL = "1day"
REQUIRED_BARS = 250


# =========================================================================== #
# Data
# =========================================================================== #

def fetch_daily_klines(adapter: KuCoinAdapter, symbol: str = KUCOIN_SYMBOL, limit: int = REQUIRED_BARS):
    """Fetch daily klines from KuCoin. Returns numpy arrays."""
    end = int(time.time())
    start = int(end - (limit + 50) * 86400)
    raw = adapter.get_klines(symbol, interval=DAILY_INTERVAL, start=start, end=end)
    if not raw or len(raw) < 200:
        raise RuntimeError(f"Got only {len(raw)} daily bars from KuCoin, need >=200")

    raw.reverse()
    raw = raw[-limit:]

    ts = np.array([int(r[0]) for r in raw], dtype=np.int64)
    ohlcv = np.array([[float(r[1]), float(r[3]), float(r[4]), float(r[2]), float(r[5])] for r in raw])

    return {
        "ts": ts,
        "open": ohlcv[:, 0],
        "high": ohlcv[:, 1],
        "low": ohlcv[:, 2],
        "close": ohlcv[:, 3],
        "volume": ohlcv[:, 4],
    }


# =========================================================================== #
# Signal
# =========================================================================== #

def compute_signal(bars: dict):
    """Compute Williams %R + EMA200 regime on daily data."""
    close = bars["close"]
    high = bars["high"]
    low = bars["low"]

    ema200 = ema(close, 200)
    regime_arr = np.zeros(len(close), dtype=np.int8)
    slope = ema_slope(ema200, 20)
    regime_arr[(close > ema200) & (slope > 0)] = 1
    regime_arr[(close < ema200) & (slope < 0)] = -1

    wpr = williams_pct_r(high, low, close, 14)
    buy, sell = signals_williams(wpr, -80, -20)

    return {
        "buy": buy,
        "sell": sell,
        "regime": regime_arr,
        "williams_r": wpr,
        "ema200": ema200,
        "slope": slope,
    }


def get_trade_decision(bars: dict, config: dict, sig: dict = None):
    """Given OHLCV data (and optional pre-computed signal), return trade decision."""
    if sig is None:
        sig = compute_signal(bars)
    i = len(bars["close"]) - 1
    cur_regime = int(sig["regime"][i])

    if not sig["buy"][i]:
        return {"action": "HOLD", "reason": f"no buy signal (W%R={sig['williams_r'][i]:.1f}, regime={cur_regime})"}

    can_short = config["allow_short"] and (
        (config["regime_short_mode"] == "bear_only" and cur_regime == -1)
        or (config["regime_short_mode"] == "bear_and_range" and cur_regime in (-1, 0))
    )

    pos_side = "short" if can_short else "long"
    direction_label = "SHORT" if can_short else "LONG"

    return {
        "action": "ENTER",
        "side": pos_side,
        "direction_label": direction_label,
        "regime": cur_regime,
        "regime_label": {1: "BULL", -1: "BEAR", 0: "RANGE"}.get(cur_regime, "UNKNOWN"),
        "williams_r": float(sig["williams_r"][i]),
        "current_price": float(bars["close"][i]),
        "ema200": float(sig["ema200"][i]),
        "ema_slope": float(sig["slope"][i]),
        "reason": f"{direction_label} signal: W%R oversold reversal ({sig['williams_r'][i]:.1f}) in {cur_regime} regime",
    }


# =========================================================================== #
# Confidence / signal-strength helpers
# =========================================================================== #

def wpr_confidence_multiplier(wpr: float) -> float:
    """Scale confidence by how decisive the oversold reversal is.

    Higher W%R (closer to 0) after a -80 break = stronger reversal momentum.
    """
    if wpr >= -60:
        return 1.4
    elif wpr >= -70:
        return 1.2
    elif wpr >= -80:
        return 1.0  # bare cross
    return 0.5  # still in oversold territory — early entry risk


# =========================================================================== #
# Position sizing
# =========================================================================== #

def calc_position(decision: dict, equity: float, config: dict):
    """Calculate position size, SL, TP given decision and equity."""
    price = decision["current_price"]
    risk_pct = config["risk_pct"]
    stop_loss_pct = config["stop_loss_pct"]
    rr = config["rr"]
    leverage = config["leverage"]
    max_frac = config["max_equity_fraction"]
    base_conf = config["confidence_floor"]
    wpr_mult = wpr_confidence_multiplier(decision["williams_r"])
    effective_conf = min(base_conf * wpr_mult, 1.0)

    max_risk = equity * risk_pct * effective_conf
    risk_per_unit = price * (stop_loss_pct / 100.0)
    raw_qty = max_risk / risk_per_unit if risk_per_unit > 0 else 0

    notional = raw_qty * price
    if leverage > 1:
        margin_needed = notional / leverage
        if margin_needed > equity * max_frac:
            raw_qty = (equity * max_frac * leverage) / price
            notional = raw_qty * price

    max_notional = equity * leverage * max_frac
    if notional > max_notional:
        raw_qty = max_notional / price
        notional = raw_qty * price

    if notional < config["min_notional"]:
        return None

    if decision["side"] == "short":
        stop = price * (1.0 + stop_loss_pct / 100.0)
        take = price * (1.0 - (stop_loss_pct * rr) / 100.0)
    else:
        stop = price * (1.0 - stop_loss_pct / 100.0)
        take = price * (1.0 + (stop_loss_pct * rr) / 100.0)

    return {
        "qty": raw_qty,
        "entry_price": price,
        "stop_loss": stop,
        "take_profit": take,
        "notional": notional,
        "margin_used": notional / leverage,
        "leverage": leverage,
        "confidence_multiplier": wpr_mult,
        "effective_confidence": effective_conf,
    }


# =========================================================================== #
# Display helpers
# =========================================================================== #

def format_open_trade(t):
    """Return a one-line summary of an open trade."""
    sl = t.get("stop_loss", 0)
    tp = t.get("take_profit", 0)
    entry = t.get("entry_price", 0)
    sz = t.get("position_size", 0)
    d = t["direction"]
    return (f"  #{t['trade_id']} {d.upper()} {sz:.6f} BTC @ ${entry:.2f} "
            f"| SL ${sl:.2f} | TP ${tp:.2f}")


def print_market_snapshot(bars: dict, sig: dict):
    """Print current market state."""
    i = len(bars["close"]) - 1
    close = bars["close"][i]
    wpr = sig["williams_r"][i]
    ema200 = sig["ema200"][i]
    slope = sig["slope"][i]
    regime = int(sig["regime"][i])
    regime_label = {1: "BULL", -1: "BEAR", 0: "RANGE"}.get(regime, "???")

    dist_pct = (close - ema200) / ema200 * 100
    vol = bars["volume"][i]

    print(f"  BTC/USDT: ${close:.2f}")
    print(f"  EMA200:   ${ema200:.2f} ({dist_pct:+.2f}%) | Slope: {slope:.6f}")
    print(f"  W%R(14):  {wpr:.1f}  |  Regime: {regime_label}  |  Volume: {vol:.0f}")
    print(f"  Bars:     {len(bars['close'])} daily  |  Latest: {datetime.fromtimestamp(bars['ts'][i], tz=timezone.utc).date()}")


# =========================================================================== #
# Main
# =========================================================================== #

def run_once(args):
    """Single run: fetch data, check signal, execute paper trade."""
    print(f"\n=== Daily Williams %R Paper Bot ===")
    print(f"Time: {datetime.now(timezone.utc).isoformat()}")
    print("-" * 50)

    ledger_path = Path(args.ledger)
    ledger = PaperTradeLedger(str(ledger_path), initial_balance=args.start_equity)
    _export_equity_curve(ledger, ledger_path)  # ensure CSV exists before we start

    # Initialize adapter
    try:
        adapter = KuCoinAdapter(
            api_key=args.api_key,
            api_secret=args.api_secret,
            passphrase=args.passphrase,
        )
    except Exception as e:
        print(f"[ERROR] Failed to init KuCoin adapter: {e}")
        return

    # Fetch daily data
    print(f"  KuCoin:   {KUCOIN_SYMBOL} {DAILY_INTERVAL}")
    try:
        bars = fetch_daily_klines(adapter)
    except Exception as e:
        print(f"[ERROR] Failed to fetch klines: {e}")
        return

    # Compute signal + market snapshot
    sig = compute_signal(bars)
    print_market_snapshot(bars, sig)

    # Ledger stats
    stats = ledger.get_statistics()
    equity = stats.get("total_pnl_usd", 0.0) + args.start_equity
    print(f"  Equity:   ${equity:.2f} (trades={stats.get('total_trades', 0)}, "
          f"WR={stats.get('win_rate', 0):.1%}, "
          f"DD={stats.get('max_drawdown_pct', 0):.1%})")

    current_price = float(bars["close"][-1])

    # Show open trade status (always)
    open_trades = ledger.get_open_trades()
    if open_trades:
        print(f"\n  -- Open Positions ({len(open_trades)}) --")
        for t in open_trades:
            print(format_open_trade(t))
    else:
        print(f"  Open:     none")

    # Monitor existing open positions (auto-close if SL/TP hit) -- non-dry only
    if not args.dry:
        closed_positions = ledger.monitor_open_positions({"BTC/USDT": current_price})
        for cp in closed_positions:
            pnl_s = f"${cp.get('net_pnl_usd', 0):+.2f}"
            print(f"\n  >>> CLOSE #{cp['trade_id']} {cp['direction'].upper()} "
                  f"closed: {cp.get('exit_reason', '?')} | PnL: {pnl_s}")

        # Re-read open list after monitoring
        open_trades = ledger.get_open_trades()
        if open_trades:
            print(f"\n  -- Still Open ({len(open_trades)}) --")
            for t in open_trades:
                print(format_open_trade(t))
            print(f"  [SKIP] {len(open_trades)} open trade(s) unresolved. Waiting.")

    # Get trade decision (skip if positions still open)
    if not open_trades:
        decision = get_trade_decision(bars, WINNING_CONFIG, sig)
        print(f"\n  Signal:   {decision['action']} | {decision.get('reason', '')}")

        if not args.dry and decision["action"] == "ENTER":
            pos = calc_position(decision, equity, WINNING_CONFIG)
            if pos is None:
                print(f"  [SKIP] Position below min notional threshold.")
            else:
                print(f"\n  -- New Position --")
                print(f"  {decision['direction_label']} {pos['qty']:.6f} BTC @ ${pos['entry_price']:.2f}")
                print(f"  Notional: ${pos['notional']:.2f} (margin: ${pos['margin_used']:.2f}, {pos['leverage']}x)")
                print(f"  SL: ${pos['stop_loss']:.2f} ({WINNING_CONFIG['stop_loss_pct']}%)  |  "
                      f"TP: ${pos['take_profit']:.2f} ({WINNING_CONFIG['stop_loss_pct']*WINNING_CONFIG['rr']}%)")
                print(f"  W%R conf: {pos['confidence_multiplier']:.1f}x (effective confidence: {pos['effective_confidence']:.2f})")

                trade_id = ledger.open_trade(
                    pair=KUCOIN_SYMBOL.replace("-", "/"),
                    direction=decision["side"],
                    entry_price=pos["entry_price"],
                    position_size=pos["qty"],
                    stop_loss=pos["stop_loss"],
                    take_profit=pos["take_profit"],
                    signal_strength=pos["confidence_multiplier"],
                    intelligence_confidence=pos["effective_confidence"],
                    intelligence_action="SELL" if decision["side"] == "short" else "BUY",
                    metadata={
                        "strategy": "williams_daily",
                        "leverage": WINNING_CONFIG["leverage"],
                        "risk_pct": WINNING_CONFIG["risk_pct"],
                        "stop_loss_pct": WINNING_CONFIG["stop_loss_pct"],
                        "rr": WINNING_CONFIG["rr"],
                        "regime": decision["regime_label"],
                        "williams_r": decision["williams_r"],
                        "ema200": round(decision["ema200"], 2),
                        "ema_slope": round(decision["ema_slope"], 6),
                        "conf_mult": pos["confidence_multiplier"],
                        "source": "daily_williams_paper_bot",
                    },
                )
                print(f"\n  >>> TRADE #{trade_id} OPENED")

        if args.dry:
            print(f"  [DRY] No trade executed.")
    elif args.dry:
        print(f"  [DRY] Open trade(s) present — no new signal checked.")

    # Final: export equity curve + print report
    _export_equity_curve(ledger, ledger_path)
    stats = ledger.get_statistics()
    if stats["total_trades"] > 0 or ledger.get_open_trades():
        print(f"\n{ledger.generate_report()}")

    # Append daily tracker log entry
    _log_tracker_entry()


def _export_equity_curve(ledger: PaperTradeLedger, ledger_path: Path):
    """Write equity curve CSV alongside the ledger."""
    eq_path = ledger_path.with_suffix(".equity.csv")
    try:
        ledger.export_equity_csv(str(eq_path))
    except Exception as e:
        print(f"  [WARN] Failed to export equity curve: {e}")


def _log_tracker_entry():
    """Append a structured daily log entry via the tracker script."""
    try:
        from scripts.track_daily_bot_state import compute_state, write_log_entry
        entry = compute_state()
        write_log_entry(entry)
        side = entry.get("open_side", "") or "none"
        price = entry.get("btc_price", "")
        reg = entry.get("regime", "")
        print(f"  [LOG] {entry['date']} | ${price} | {reg} | {side.upper() or 'NO TRADE'}")
    except Exception as e:
        print(f"  [LOG] tracker skipped: {e}")


def run_continuous(args):
    """Run every 24h."""
    print(f"[CONTINUOUS] Starting daily loop. Will run every 24 hours.")
    while True:
        run_once(args)
        print(f"\nSleeping 24h... (Ctrl+C to stop)")
        time.sleep(86400)


def main():
    ap = argparse.ArgumentParser(description="Daily Williams %R Paper Trading Bot")
    ap.add_argument("--continuous", action="store_true", help="Run every 24h")
    ap.add_argument("--dry", action="store_true", help="Print signal only, no trade")
    ap.add_argument("--ledger", default="data/daily_williams_ledger.json")
    ap.add_argument("--start-equity", type=float, default=200.0)
    ap.add_argument("--api-key", default=None)
    ap.add_argument("--api-secret", default=None)
    ap.add_argument("--passphrase", default=None)
    args = ap.parse_args()

    if not args.api_key:
        import os
        args.api_key = os.getenv("KUCOIN_API_KEY", "")
    if not args.api_secret:
        import os
        args.api_secret = os.getenv("KUCOIN_API_SECRET", "")
    if not args.passphrase:
        import os
        args.passphrase = os.getenv("KUCOIN_API_PASSPHRASE", "")

    if not args.api_key or not args.api_secret or not args.passphrase:
        print("[ERROR] KuCoin API credentials required.")
        sys.exit(1)

    if args.continuous:
        run_continuous(args)
    else:
        run_once(args)


if __name__ == "__main__":
    main()
