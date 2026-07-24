#!/usr/bin/env python3
"""
Daily bot state tracker — appends structured log entry to data/daily_williams_log.csv.

Run this (or it auto-runs after the paper bot) to build a permanent record.
View log anytime: type "./scripts/track_daily_bot_state.py --show"
"""
import argparse, csv, json, os, sys, time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

LEDGER_PATH = Path("data/daily_williams_ledger.json")
LOG_PATH = Path("data/daily_williams_log.csv")
SUMMARY_PATH = Path("data/daily_williams_summary.json")


# ============================================================
# Indicators (same as the bot)
# ============================================================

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


# ============================================================
# Core
# ============================================================

def load_ledger() -> dict:
    if LEDGER_PATH.exists():
        with open(LEDGER_PATH) as f:
            return json.load(f)
    return {"trades": [], "next_id": 1}

def load_log() -> list:
    if not LOG_PATH.exists():
        return []
    with open(LOG_PATH, newline="") as f:
        return list(csv.DictReader(f))

def write_log_entry(entry: dict):
    fieldnames = [
        "date", "btc_price", "williams_r", "regime", "ema200",
        "open_trade_id", "open_side", "open_entry", "open_sl", "open_tp",
        "trade_status", "pnl_closed_usd", "win_count", "loss_count",
        "total_pnl_usd", "equity_usd", "max_dd_pct",
    ]
    # Replace all entries for today with single latest entry
    existing = load_log()
    today = entry["date"]
    existing = [row for row in existing if row["date"] != today]
    existing.append(entry)

    with open(LOG_PATH, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(existing)

    SUMMARY_PATH.write_text(json.dumps({
        "entries": len(existing),
        "last_update": today,
        "last_entry": entry,
        "open_trade_id": entry.get("open_trade_id", ""),
    }, indent=2))


def compute_state():
    """Read the ledger + compute current W%R from KuCoin data."""
    ledger = load_ledger()
    trades = ledger.get("trades", [])

    # Find open trade
    open_trade = None
    for t in trades:
        if t.get("status") == "OPEN":
            open_trade = t
            break

    # Try to fetch fresh daily data for W%R
    btc_price = None
    williams_r = None
    regime = None
    ema200_val = None

    try:
        from src.execution.exchange_adapter import KuCoinAdapter
        adapter = KuCoinAdapter(
            api_key=os.getenv("KUCOIN_API_KEY", ""),
            api_secret=os.getenv("KUCOIN_API_SECRET", ""),
            passphrase=os.getenv("KUCOIN_API_PASSPHRASE", ""),
        )
        end = int(time.time())
        start = int(end - 300 * 86400)
        raw = adapter.get_klines("BTC-USDT", interval="1day", start=start, end=end)
        if raw and len(raw) >= 200:
            raw.reverse()
            close = np.array([float(r[4]) for r in raw])
            high = np.array([float(r[3]) for r in raw])
            low = np.array([float(r[2]) for r in raw])
            btc_price = close[-1]
            williams_r = float(williams_pct_r(high, low, close, 14)[-1])
            ema_arr = ema(close, 200)
            ema200_val = float(ema_arr[-1])
            slope = float(ema_slope(ema_arr, 20)[-1])
            regime_val = 0
            if close[-1] > ema_arr[-1] and slope > 0:
                regime_val = 1
            elif close[-1] < ema_arr[-1] and slope < 0:
                regime_val = -1
            regime = {1: "BULL", -1: "BEAR", 0: "RANGE"}.get(regime_val, "?")
    except Exception:
        # Fall back to ledger entry data if KuCoin fetch fails
        if open_trade:
            btc_price = open_trade.get("entry_price")
            md = open_trade.get("metadata", {})
            williams_r = md.get("williams_r")
            regime = md.get("regime")
        pass

    # Compute stats
    closed = [t for t in trades if t.get("status") == "CLOSED"]
    wins = sum(1 for t in closed if (t.get("net_pnl_usd") or 0) > 0)
    losses = sum(1 for t in closed if (t.get("net_pnl_usd") or 0) <= 0)
    total_pnl = sum(t.get("net_pnl_usd") or 0 for t in closed)

    # Track trades that closed TODAY
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    closed_today = [
        t for t in closed
        if t.get("exit_time") and datetime.fromtimestamp(t["exit_time"], tz=timezone.utc).strftime("%Y-%m-%d") == today
    ]
    pnl_today = sum(t.get("net_pnl_usd") or 0 for t in closed_today)
    trade_status = "open"
    if closed_today:
        trade_status = f"closed({len(closed_today)})"

    # Max DD from trades
    peak = 0.0
    max_dd = 0.0
    for t in sorted(closed, key=lambda x: x.get("exit_time", 0)):
        peak = max(peak, total_pnl)
        dd = peak - total_pnl
        max_dd = max(max_dd, dd)

    entry = {
        "date": today,
        "btc_price": f"{btc_price:.2f}" if btc_price else "",
        "williams_r": f"{williams_r:.1f}" if williams_r is not None else "",
        "regime": regime or "",
        "ema200": f"{ema200_val:.2f}" if ema200_val else "",
        "open_trade_id": str(open_trade.get("trade_id", "")) if open_trade else "",
        "open_side": open_trade.get("direction", "") if open_trade else "",
        "open_entry": f"{open_trade['entry_price']:.2f}" if open_trade else "",
        "open_sl": f"{open_trade['stop_loss']:.2f}" if open_trade else "",
        "open_tp": f"{open_trade['take_profit']:.2f}" if open_trade else "",
        "trade_status": trade_status,
        "pnl_closed_usd": f"{pnl_today:.2f}" if pnl_today else "0.00",
        "win_count": str(wins),
        "loss_count": str(losses),
        "total_pnl_usd": f"{total_pnl:.2f}",
        "equity_usd": f"{200.0 + total_pnl:.2f}",
        "max_dd_pct": f"{max_dd / (200.0 + peak) * 100:.1f}" if peak > 0 else "0.0",
    }
    return entry


def show_log(lines: int = 20):
    log = load_log()
    if not log:
        print("No log entries yet.")
        return
    print(f"\n=== Daily Bot Log ({len(log)} entries) ===")
    print(f"{'Date':<12} {'Price':>9} {'W%R':>7} {'Regime':<6} {'Trade':<12} {'PnL':>8} {'W/L':<6} {'Equity':>8}")
    print("-" * 75)
    for row in log[-lines:]:
        date = row.get("date", "")[-5:]
        price = row.get("btc_price", "")
        wr = row.get("williams_r", "")
        reg = row.get("regime", "")
        side = row.get("open_side", "")
        status = row.get("trade_status", "")
        trade = f"{side} {status}"[:12]
        pnl = row.get("pnl_closed_usd", "")
        wl = f"{row.get('win_count','0')}-{row.get('loss_count','0')}"
        eq = row.get("equity_usd", "")
        print(f"{date:<12} {price:>9} {wr:>7} {reg:<6} {trade:<12} {pnl:>8} {wl:<6} {eq:>8}")
    print()


# ============================================================
# CLI
# ============================================================

def main():
    ap = argparse.ArgumentParser(description="Track daily bot state")
    ap.add_argument("--show", action="store_true", help="Show the log")
    ap.add_argument("--lines", type=int, default=20, help="Lines to show")
    args = ap.parse_args()

    if args.show:
        show_log(args.lines)
        return

    entry = compute_state()
    write_log_entry(entry)
    today = entry["date"]
    side = entry.get("open_side", "") or "none"
    price = entry.get("btc_price", "")
    wr = entry.get("williams_r", "")
    reg = entry.get("regime", "")
    pnl = entry.get("pnl_closed_usd", "0.00")
    print(f"[TRACK] {today} | BTC ${price} | W%R({wr}) | {reg} | {side.upper() or 'NO TRADE'} | PnL: ${pnl}")


if __name__ == "__main__":
    main()
