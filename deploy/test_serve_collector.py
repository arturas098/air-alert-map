"""Offline checks for persistence, redaction, and stale-data health."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timedelta, timezone
import serve_collector as s

class TestPersistence(unittest.TestCase):
    def test_roundtrip_and_health(self):
        with tempfile.TemporaryDirectory() as d, patch.object(s, "PUBLIC", Path(d)):
            p = Path(d) / "alerts.json"
            doc = {"_meta": {"checked": datetime.now(timezone.utc).isoformat()},
                   "LTU": {"level": "none"}}
            s.atomic_json(p, doc)
            self.assertEqual(json.loads(p.read_text()), doc)
            self.assertEqual(s.health(), 0)
            doc["_meta"]["checked"] = (datetime.now(timezone.utc) - timedelta(minutes=21)).isoformat()
            s.atomic_json(p, doc)
            self.assertEqual(s.health(), 1)
            self.assertFalse(p.with_suffix(".tmp").exists())
            s.atomic_json(Path(d) / "history.json", {"snaps": [{"t": "example", "d": {}}]})
            self.assertEqual(s.read_history()[0]["t"], "example")

    def test_redact(self):
        with patch.dict(os.environ, {"UKRAINEALARM_KEY": "example-key", "ALERTS_IN_UA_TOKEN": "example-token"}):
            result = s.sanitize({"err": "example-key / example-token"})
            self.assertEqual(result["err"], "[redacted] / [redacted]")

if __name__ == "__main__":
    unittest.main()
