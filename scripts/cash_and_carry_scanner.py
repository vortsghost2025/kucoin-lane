#!/usr/bin/env python3
"""
Cash-and-Carry Scanner

Finds KuCoin pairs where spot long + futures short earns positive funding.
Scans every spot+futures pair, ranks by annualized return, filters by liquidity.

Usage:
    python scripts/cash_and_carry_scanner.py              # top 15
    python scripts/cash_and_carry_scanner.py --all        # all pairs
    python scripts/cash_and_carry_scanner.py --top 30     # custom
    python scripts/cash_and_carry_scanner.py --min-apy 50 # filter by APY
"""
import argparse, json, sys, time
from pathlib import Path

import requests

FUTURES_BASE = "https://api-futures.kucoin.com"
SPOT_BASE = "https://api.kucoin.com"

CACHE_DIR = Path("data/cache")
CACHE_TTL = 300  # 5 min


def _fetch(url: str, cache_key: str = None) -> dict:
    if cache_key:
        cache_file = CACHE_DIR / cache_key
        if cache_file.exists() and time.time() - cache_file.stat().st_mtime < CACHE_TTL:
            return json.loads(cache_file.read_text())
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    data = r.json()
    if cache_key:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps(data))
    return data


def build_spot_set() -> set:
    """Return set of base currencies with active USDT spot pairs."""
    raw = _fetch(f"{SPOT_BASE}/api/v2/symbols", "spot_symbols.json")
    spot = set()
    for s in raw.get("data", []):
        if s["symbol"].endswith("-USDT") and s.get("enableTrading", False):
            spot.add(s["symbol"].replace("-USDT", ""))
    return spot


def build_futures_map() -> dict:
    """Return {base_coin: {funding_8h_pct, last_price}} for all futures."""
    raw = _fetch(f"{FUTURES_BASE}/api/v1/contracts/active", "futures_contracts.json")
    out = {}
    for c in raw.get("data", []):
        sym = c.get("symbol", "")
        if not sym.endswith("USDTM"):
            continue
        base = sym.replace("USDTM", "")
        rate_raw = c.get("fundingFeeRate")
        if rate_raw is None:
            continue
        rate_pct = float(rate_raw) * 100
        out[base] = {
            "funding_8h_pct": rate_pct,
            "funding_annual_pct": rate_pct * 3 * 365,
            "last_price": float(c.get("lastTradePrice", 0)),
            "volume_24h": float(c.get("turnoverOf24h", 0)),
        }
    return out


def fetch_orderbook_spread(base: str) -> dict:
    """Fetch spot orderbook to estimate spread + top liquidity."""
    try:
        raw = _fetch(f"{SPOT_BASE}/api/v1/market/orderbook/level2_100?symbol={base}-USDT", None)
        data = raw.get("data", {})
        bids = data.get("bids", [])
        asks = data.get("asks", [])
        if not bids or not asks:
            return {"spread_pct": None, "top_bid_size": 0, "top_ask_size": 0, "top_bid_notional": 0}
        best_bid = float(bids[0][0])
        best_ask = float(asks[0][0])
        spread = (best_ask - best_bid) / best_bid * 100 if best_bid > 0 else None
        bid_size = sum(float(b[1]) for b in bids[:5])
        top_bid_notional = bid_size * best_bid
        return {"spread_pct": spread, "top_bid_size": bid_size, "top_ask_size": sum(float(a[1]) for a in asks[:5]), "top_bid_notional": top_bid_notional}
    except Exception as e:
        return {"spread_pct": None, "top_bid_size": 0, "top_ask_size": 0, "top_bid_notional": 0}


def scanner(min_apy: float = 0, top_n: int = 15):
    spot = build_spot_set()
    futures = build_futures_map()

    # Find overlap with positive funding
    candidates = []
    for base, fdata in futures.items():
        if base not in spot:
            continue
        if fdata["funding_8h_pct"] <= 0:
            continue
        apy = fdata["funding_annual_pct"]
        if apy < min_apy:
            continue
        candidates.append((base, fdata))

    candidates.sort(key=lambda x: x[1]["funding_8h_pct"], reverse=True)
    if top_n:
        candidates = candidates[:top_n]

    if not candidates:
        print("No candidates found matching criteria.")
        return

    # Enrich with orderbook data (parallel-ish by fetching in batch)
    results = []
    for base, fdata in candidates:
        ob = fetch_orderbook_spread(base)
        results.append({**fdata, "base": base, **ob})

    # Print
    print(f"\n{'='*80}")
    print(f"  CASH-AND-CARRY SCANNER  |  {len(results)} candidates")
    print(f"{'='*80}")
    print(f"{'Coin':<10} {'Funding/8h':>10} {'APY':>8} {'Spread':>8} {'Liq(5)':>10} {'Price':>10} {'Vol24h':>12}")
    print(f"{'-'*10} {'-'*10} {'-'*8} {'-'*8} {'-'*10} {'-'*10} {'-'*12}")
    for r in results:
        sp = f"{r['spread_pct']:.3f}%" if r["spread_pct"] is not None else "N/A"
        liq = f"${r['top_bid_notional']:,.0f}" if r["top_bid_notional"] else "?"
        vol = f"${r['volume_24h']:,.0f}" if r["volume_24h"] else "?"
        price = f"${r['last_price']:.4f}"
        print(f"{r['base']:<10} {r['funding_8h_pct']:>9.4f}% {r['funding_annual_pct']:>6.0f}% {sp:>8} {liq:>10} {price:>10} {vol:>12}")

    print(f"\n{'='*80}")
    print(f"  Best 3 for live carry:")
    print(f"{'='*80}")
    for r in results[:3]:
        daily_earn = (r["funding_8h_pct"] / 100) * 3  # 3x funding per day on $1 notional
        sp_str = f"{r['spread_pct']:.3f}%" if r["spread_pct"] is not None else "N/A"
        liq_str = f"${r['top_bid_notional']:,.0f}" if r["top_bid_notional"] else "?"
        print(f"  {r['base']:<8} | {r['funding_annual_pct']:.0f}%/yr | "
              f"Spread {sp_str} | Liq {liq_str} | "
              f"Earns ${daily_earn*100:.2f}/day per $100 per side")


def main():
    ap = argparse.ArgumentParser(description="Cash-and-Carry Scanner")
    ap.add_argument("--all", action="store_true", help="Show all candidates")
    ap.add_argument("--top", type=int, default=15, help="Top N candidates")
    ap.add_argument("--min-apy", type=float, default=0, help="Minimum APY filter")
    args = ap.parse_args()

    scanner(
        min_apy=args.min_apy,
        top_n=None if args.all else args.top,
    )


if __name__ == "__main__":
    main()
