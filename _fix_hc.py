from pathlib import Path
p = Path("/home/we4free/agent/repos/kucoin-lane/docker-compose.yml")
text = p.read_text(encoding="utf-8")
old = '    healthcheck:\n      test: ["CMD", "sh", "-c", "test -f /app/lanes/kucoin/inbox/SESSION_STATE.json"]\n      interval: 30s\n      timeout: 10s\n      retries: 3\n      start_period: 30s'
new = '    healthcheck:\n      test: ["CMD", "python", "-c", "import os, time; h=\\'/app/lanes/kucoin/inbox/SESSION_STATE.json\\'; exit(0 if os.path.exists(h) and time.time()-os.path.getmtime(h)<300 else 1)"]\n      interval: 30s\n      timeout: 10s\n      retries: 3\n      start_period: 30s'
if old not in text:
    raise SystemExit("old block not found")
p.write_text(text.replace(old, new), encoding="utf-8")
print("ok")
