from pathlib import Path
import yaml

p = Path("/home/we4free/agent/repos/kucoin-lane/docker-compose.yml")
obj = yaml.safe_load(p.read_text(encoding="utf-8"))

obj["services"]["kucoin-lane"]["healthcheck"] = {
    "test": [
        "CMD",
        "python",
        "-c",
        "import os, time; h='/app/lanes/kucoin/inbox/SESSION_STATE.json'; exit(0 if os.path.exists(h) and time.time()-os.path.getmtime(h)<300 else 1)",
    ],
    "interval": "30s",
    "timeout": "10s",
    "retries": 3,
    "start_period": "30s",
}

p.write_text(yaml.dump(obj, default_flow_style=False, sort_keys=False, allow_unicode=True), encoding="utf-8")
print("fixed")
