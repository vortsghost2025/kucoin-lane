import requests

urls = [
    "https://api-futures.kucoin.com/api/v1/contracts/XBTUSDTM",
    "https://api-futures.kucoin.com/api/v1/funding-rate/XBTUSDTM/current",
    "https://api-futures.kucoin.com/api/v1/leverage/XBTUSDTM",
    "https://api-futures.kucoin.com/api/v1/mark-price/XBTUSDTM/current",
    "https://api-futures.kucoin.com/api/v1/contracts",
]

for u in urls:
    try:
        r = requests.get(u, timeout=10)
        name = u.split("/")[-1]
        print(f"{r.status_code} {name}")
        if r.status_code == 200:
            d = r.json().get("data", {})
            ks = list(d.keys())[:10] if isinstance(d, dict) else str(type(d))
            print(f"  keys: {ks}")
    except Exception as e:
        print(f"ERR {u.split('/')[-1]}: {e}")
