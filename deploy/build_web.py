"""Remove browser requests to GitHub raw data only in the Docker build."""
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "web/src.html"
src = path.read_text(encoding="utf-8")
for name, raw, filename in (
    ("DATA_URLS", "RAW", "alerts.json"),
    ("HIST_URLS", "HIST_RAW", "history.json"),
):
    import re
    src, n = re.subn(r"^const " + name + r" = .*;$",
                     f'const {name} = ["{filename}"];', src, flags=re.M)
    if n != 1:
        raise RuntimeError(f"Expected exactly one {name} declaration, got {n}")
    src, n = re.subn(r"^const " + raw + r"=.*$",
                     "", src, flags=re.M)
    if n != 1:
        raise RuntimeError(f"Expected exactly one {raw} declaration, got {n}")
path.write_text(src, encoding="utf-8")
