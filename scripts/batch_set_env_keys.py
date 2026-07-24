"""One-step key writer. Accepts key=value pairs (JSON or text) and merges into .env."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ENV_PATH = Path("/home/we4free/agent/repos/kucoin-lane/.env")
KEYS = [
    "KUCOIN_API_KEY", "KUCOIN_API_SECRET", "KUCOIN_API_PASSPHRASE",
    "XAI_API_KEY", "PUMPFUN_API_KEY", "DEXSCREENER_API_KEY",
    "BIRDEYE_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID",
    "TELEGRAM_API_ID", "TELEGRAM_API_HASH", "TELEGRAM_PHONE",
    "SOLANA_RPC_URL", "HELIUS_API_KEY",
]


def load_env(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)", line)
            if m:
                data[m.group(1)] = m.group(2)
    return data


def save_env(path: Path, data: dict[str, str]) -> None:
    existing = load_env(path)
    existing.update(data)
    lines = [f"{k}={existing[k]}" for k in KEYS if k in existing]
    if path.exists():
        extra = []
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)", line)
            if m and m.group(1) not in KEYS:
                extra.append(line)
        if extra:
            lines.extend(extra)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    overrides: dict[str, str] = {}
    if sys.argv[-1:] == ["--json"] or (len(sys.argv) > 1 and sys.argv[1] == "--json"):
        raw = sys.stdin.read().strip()
        if raw:
            overrides = json.loads(raw)
    else:
        for line in sys.stdin.read().splitlines():
            line = line.strip()
            if not line or "=" not in line:
                continue
            k, _, v = line.partition("=")
            overrides[k.strip()] = v.strip()

    overrides = {k: v for k, v in overrides.items() if k in KEYS}
    if not overrides:
        print("No valid keys provided. Expected key=value input.", file=sys.stderr)
        return 1

    save_env(ENV_PATH, overrides)
    print(f"Updated {len(overrides)} key(s) in {ENV_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
