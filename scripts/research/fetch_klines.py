#!/usr/bin/env python3
"""Download KuCoin Spot klines for BTC (Spot API works with historical params)."""
from __future__ import annotations
import sys
from pathlib import Path
_repo_root = Path(__file__).resolve().parent.parent.parent
if str(_repo_root) not in sys.path:
    sys.path.insert(0, str(_repo_root))

import csv
import time as time_mod
import requests

BASE_URL = "https://api.kucoin.com"

GRANULARITY = {15: "15min", 60: "1hour"}

def fetch_chunk(symbol, tf_str, start_at, end_at):
    url = f"{BASE_URL}/api/v1/market/candles"
    params = {"symbol": symbol, "type": tf_str, "startAt": start_at, "endAt": end_at}
    try:
        resp = requests.get(url, params=params, timeout=15)
        if resp.status_code != 200:
            return None
        data = resp.json().get("data")
        if not data:
            return None
        # API returns newest-first, reverse to oldest-first
        return sorted(data, key=lambda x: int(x[0]))
    except Exception:
        return None

def download(symbol, granularity_minutes, output_path, years=5.0):
    now = int(time_mod.time())
    earliest = now - int(years * 365.25 * 86400)
    chunk_seconds = 86400 * 28  # 28 days per chunk
    tf_str = GRANULARITY[granularity_minutes]

    csv_path = Path(output_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    all_rows = []
    s, e = earliest, min(earliest + chunk_seconds, now)
    total = 0

    print(f"Downloading {granularity_minutes}min klines for {symbol}...")

    while s < now:
        data = fetch_chunk(symbol, tf_str, s, e)
        if data:
            all_rows.extend(data)
            total += len(data)
            fts = time_mod.strftime('%Y-%m-%d', time_mod.gmtime(int(data[0][0])))
            lts = time_mod.strftime('%Y-%m-%d', time_mod.gmtime(int(data[-1][0])))
            print(f"  +{len(data):4d} bars  total {total:6d}  ({fts} -> {lts})")
        else:
            print(f"  empty chunk ({s} -> {e})")
            break
        s = e
        e = min(s + chunk_seconds, now)

    if not all_rows:
        print("ERROR: no data fetched")
        return

    # Dedup
    seen = set()
    clean = []
    for row in all_rows:
        ts = int(row[0])
        if ts in seen:
            continue
        seen.add(ts)
        # API: [time, open, close, high, low, volume, turnover]
        # We want: [ts, open, high, low, close, volume]
        clean.append([ts, float(row[1]), float(row[3]), float(row[4]), float(row[2]), float(row[5])])

    clean.sort(key=lambda x: x[0])

    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ts", "open", "high", "low", "close", "volume"])
        writer.writerows(clean)

    print(f"\nDone. {len(clean)} bars -> {csv_path}")
    print(f"  {time_mod.strftime('%Y-%m-%d %H:%M', time_mod.gmtime(clean[0][0]))} to "
          f"{time_mod.strftime('%Y-%m-%d %H:%M', time_mod.gmtime(clean[-1][0]))}")
    print(f"  Duration: {(clean[-1][0] - clean[0][0]) / 86400:.1f} days")

if __name__ == "__main__":
    download("BTC-USDT", 60, "data/btc_usdt_1h.csv", 5.0)
    download("BTC-USDT", 15, "data/btc_usdt_15m.csv", 5.0)
