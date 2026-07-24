#!/usr/bin/env python3
"""
Fetch daily OHLCV from KuCoin Futures for 5 major pairs.
Public endpoint, no API keys needed.
"""
import csv, json, sys, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

FUTURES_BASE = "https://api-futures.kucoin.com"
KLINE_URL = FUTURES_BASE + "/api/v1/kline/query"
SYMBOLS = ["ETHUSDTM", "SOLUSDTM", "BNBUSDTM", "XRPUSDTM", "DOGEUSDTM"]
DAY_MS = 86400_000
MAX_CANDLES = 500
OUT_DIR = Path("data")


def get_json(url: str, params: dict | None = None):
    if params:
        url += "?" + urlencode(params)
    for attempt in range(1, 6):
        try:
            req = Request(url, headers={"User-Agent": "kucoin-futures-fetcher/1.0"})
            with urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as e:
            err = e
            sleep = min(2**attempt, 20)
            print(f"  retry {attempt}/5: {e}; sleep {sleep}s", file=sys.stderr)
            time.sleep(sleep)
    raise RuntimeError(f"failed after 5 retries: {url}")


def fetch_daily(symbol: str, years: float = 2.0):
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    start_ms = now_ms - int(years * 365.25 * DAY_MS)
    all_rows = {}
    cursor = start_ms
    chunk_ms = (MAX_CANDLES - 1) * DAY_MS

    while cursor <= now_ms:
        chunk_end = min(cursor + chunk_ms, now_ms)
        params = {"symbol": symbol, "granularity": 1440, "from": cursor, "to": chunk_end}
        payload = get_json(KLINE_URL, params)
        if payload.get("code") != "200000":
            raise RuntimeError(f"API error for {symbol}: {payload}")
        rows = payload.get("data") or []
        for row in rows:
            if row and len(row) >= 6:
                all_rows[int(row[0])] = row
        cursor = chunk_end + DAY_MS
        time.sleep(0.25)

    return [all_rows[k] for k in sorted(all_rows)]


def write_csv(symbol: str, rows: list) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    name = symbol.lower().replace("usdtm", "_usdt_1d.csv")
    path = OUT_DIR / name
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "open", "high", "low", "close", "volume"])
        for row in rows:
            w.writerow([int(row[0]), row[1], row[2], row[3], row[4], row[6] if len(row) > 6 else row[5]])
    return path


def main():
    for sym in SYMBOLS:
        print(f"Fetching {sym}...", file=sys.stderr)
        try:
            rows = fetch_daily(sym, years=2.0)
            path = write_csv(sym, rows)
            d1 = datetime.fromtimestamp(rows[0][0]/1000, timezone.utc).date()
            d2 = datetime.fromtimestamp(rows[-1][0]/1000, timezone.utc).date()
            print(f"  {path}: {len(rows)} bars, {d1} to {d2}", file=sys.stderr)
        except Exception as e:
            print(f"  FAILED {sym}: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
