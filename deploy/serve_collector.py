"""Run the existing collector on a VPS without GitHub publish credentials."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "collector"))
from loop import add_snapshot, HISTORY_H, backfill_kgd

STATE = Path(os.environ.get("STATE_DIR", "/state"))
PUBLIC = STATE / "public"
PRIVATE = STATE / "private"
INTERVAL = max(30, int(os.environ.get("INTERVAL", "90")))
os.environ.setdefault("UA_CACHE_DIR", str(PRIVATE))

def atomic_json(path, data):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    tmp.chmod(0o644)
    tmp.replace(path)

def sanitize(data):
    # Collector errors may contain credentials; defensively redact exact key values.
    text = json.dumps(data, ensure_ascii=False)
    for name in ("UKRAINEALARM_KEY", "ALERTS_IN_UA_TOKEN"):
        secret = os.environ.get(name)
        if secret:
            text = text.replace(json.dumps(secret, ensure_ascii=False)[1:-1], "[redacted]")
    return json.loads(text)

def read_history():
    try:
        value = json.loads((PUBLIC / "history.json").read_text(encoding="utf-8"))
        return value["snaps"] if isinstance(value.get("snaps"), list) else []
    except (OSError, ValueError, KeyError, TypeError):
        return []

def run_once():
    # A new Python process is important: the original collector sets NOW at import.
    p = subprocess.run([sys.executable, str(ROOT / "collector/collector.py"), "--print"],
                       capture_output=True, text=True, timeout=180, check=True)
    data = sanitize(json.loads(p.stdout))
    if not isinstance(data, dict) or not data.get("_meta", {}).get("checked"):
        raise ValueError("Missing collector timestamp")
    return data

def health():
    try:
        doc = json.loads((PUBLIC / "alerts.json").read_text(encoding="utf-8"))
        stamp = datetime.fromisoformat(doc["_meta"]["checked"].replace("Z", "+00:00"))
        age = (datetime.now(timezone.utc) - stamp).total_seconds()
        return 0 if -60 <= age < 20 * 60 else 1
    except (OSError, ValueError, KeyError, TypeError):
        return 1

def main():
    if "--health" in sys.argv:
        return health()
    PUBLIC.mkdir(parents=True, exist_ok=True)
    PRIVATE.mkdir(parents=True, exist_ok=True)
    hist = read_history()
    # Retain original historical reconstruction on startup; errors do not stop collection.
    try:
        hist = sanitize(backfill_kgd(hist))
    except Exception as exc:
        print("History initialization failed:", type(exc).__name__, flush=True)
    while True:
        t = time.monotonic()
        try:
            data = run_once()
            hist = add_snapshot(hist, data)
            atomic_json(PUBLIC / "history.json", {"hours": HISTORY_H, "snaps": hist})
            atomic_json(PUBLIC / "alerts.json", data)
            print("Collected", data["_meta"]["checked"], flush=True)
        except Exception as exc:
            # Keep the last known data with its original timestamp; the UI marks it stale.
            print("Collection failed:", type(exc).__name__, flush=True)
        if "--once" in sys.argv:
            return health()
        time.sleep(max(5, INTERVAL - (time.monotonic() - t)))

if __name__ == "__main__":
    sys.exit(main())
