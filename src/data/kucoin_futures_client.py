import logging
import requests
from typing import Optional, Dict, Any

LOGGER = logging.getLogger(__name__)
BASE_URL = "https://api-futures.kucoin.com"

def _get_json(endpoint: str, timeout: int = 10) -> Optional[Dict[str, Any]]:
    url = f"{BASE_URL}{endpoint}"
    try:
        resp = requests.get(url, timeout=timeout)
        if resp.status_code != 200:
            LOGGER.debug("GET %s → %s (non-200)", url, resp.status_code)
            return None
        return resp.json().get("data")
    except Exception as exc:
        LOGGER.debug("GET %s error: %s", url, exc)
        return None


def fetch_current_funding_rate(symbol: str = "XBTUSDTM") -> Optional[Dict[str, Any]]:
    """Return the current funding rate dict (may be None)."""
    return _get_json(f"/api/v1/funding-rate/{symbol}/current")


def fetch_mark_price(symbol: str = "XBTUSDTM") -> Optional[Dict[str, Any]]:
    """Return the current mark price dict (may be None)."""
    return _get_json(f"/api/v1/mark-price/{symbol}/current")


def fetch_contract_details(symbol: str = "XBTUSDTM") -> Optional[Dict[str, Any]]:
    """Return contract metadata dict (fallback to full list if needed)."""
    data = _get_json(f"/api/v1/contracts/{symbol}")
    if data:
        return data
    all_contracts = _get_json("/api/v1/contracts")
    if isinstance(all_contracts, list):
        for c in all_contracts:
            if c.get("symbol") == symbol or c.get("rootSymbol") == symbol:
                return c
    return None
