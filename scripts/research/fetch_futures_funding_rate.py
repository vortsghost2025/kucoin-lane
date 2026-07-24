#!/usr/bin/env python3
"""
Fetches real KuCoin futures data:
  - Current funding rate for a symbol (default XBTUSDTM)
  - Contract / leverange / margin settings if available

Examples:
    python3 scripts/research/fetch_futures_funding_rate.py
    python3 scripts/research/fetch_futures_funding_rate.py --symbol XBTUSDTM
"""

import argparse
import time
import requests


def fetch_funding_rate(symbol: str = "XBTUSDTM", timeout: int = 10) -> dict:
    url = (
        f"https://api-futures.kucoin.com/api/v1/funding-rate/{symbol}/current"
    )
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    return r.json().get("data", {})


def fetch_mark_price(symbol: str = "XBTUSDTM", timeout: int = 10) -> dict:
    url = (
        f"https://api-futures.kucoin.com/api/v1/mark-price/{symbol}/current"
    )
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    return r.json().get("data", {})


def fetch_contract(symbol: str = "XBTUSDTM", timeout: int = 10) -> dict:
    url = (
        f"https://api-futures.kucoin.com/api/v1/contracts/{symbol}"
    )
    r = requests.get(url, timeout=timeout)
    if r.status_code == 404:
        # fallback: list all and locate
        all_url = "https://api-futures.kucoin.com/api/v1/contracts"
        r = requests.get(all_url, timeout=timeout)
        r.raise_for_status()
        for item in r.json().get("data", []):
            if item.get("symbol") == symbol or item.get("rootSymbol") == symbol:
                return item
        return {}
    r.raise_for_status()
    return r.json().get("data", {})


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Fetch live KuCoin futures funding / mark / contract data"
    )
    ap.add_argument(
        "--symbol", default="XBTUSDTM", help="Futures symbol, e.g. XBTUSDTM"
    )
    ap.add_argument(
        "--sleep", type=int, default=0, help="Optional seconds between samples (0 = once)"
    )
    ap.add_argument(
        "--iterations", type=int, default=1, help="How many times to sample (only if sleep>0)"
    )
    args = ap.parse_args()

    it = 0
    while True:
        it += 1
        try:
            funding = fetch_funding_rate(args.symbol)
            mark = fetch_mark_price(args.symbol)
        except Exception as e:
            print(f"ERROR fetching {args.symbol}: {e}")
            funding = {}
            mark = {}

        print("=" * 60)
        print(f"Symbol     : {args.symbol}")
        print(f"Time       : {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}")

        if funding:
            print("\nFunding Rate (current)")
            print(f"  symbol            : {funding.get('symbol')}")
            print(f"  value             : {funding.get('value')}")
            print(f"  dailyInterestRate : {funding.get('dailyInterestRate')}")
            print(f"  fundingRateCap    : {funding.get('fundingRateCap')}")
            print(f"  fundingRateFloor  : {funding.get('fundingRateFloor')}")
            print(f"  timePoint         : {funding.get('timePoint')}")
            print(f"  nextFundingTime  : {funding.get('fundingTime')}")
        else:
            print("\nFunding Rate: UNAVAILABLE")

        if mark:
            print("\nMark Price (current)")
            print(f"  symbol  : {mark.get('symbol')}")
            print(f"  value   : {mark.get('value')}")
            print(f"  timePoint: {mark.get('timePoint')}")
        else:
            print("\nMark Price: UNAVAILABLE")

        print("=" * 60)

        if args.sleep <= 0 or it >= args.iterations:
            break
        time.sleep(args.sleep)


if __name__ == "__main__":
    main()
