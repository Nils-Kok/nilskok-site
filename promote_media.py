#!/usr/bin/env python3
"""Move reviewed items out of data/media_pending.yaml.
decision: yes -> data/media.yaml ; decision: no -> data/media_rejected.yaml ; pending stays.
"""
from pathlib import Path
import yaml

DATA = Path(__file__).resolve().parent.parent / "data"
load = lambda n: (yaml.safe_load((DATA / n).read_text(encoding="utf-8")) or []) if (DATA / n).exists() else []
dump = lambda n, d, head="": (DATA / n).write_text(head + yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")

pending, media, rejected = load("media_pending.yaml"), load("media.yaml"), load("media_rejected.yaml")
keep = []
for m in pending:
    d = str(m.get("decision", "pending")).lower()
    if d in ("yes", "true", "y"):
        media.append({k: m.get(k) for k in ("date", "outlet", "title", "url", "lang", "type", "related") if m.get(k) is not None})
    elif d in ("no", "false", "n"):
        rejected.append({"title": m.get("title"), "url": m.get("url")})
    else:
        keep.append(m)
media.sort(key=lambda m: str(m.get("date")), reverse=True)
dump("media.yaml", media, "# Approved coverage. Edit freely.\n")
dump("media_rejected.yaml", rejected, "# Rejected candidates, kept so they are not suggested again.\n")
dump("media_pending.yaml", keep, "# Set decision to yes or no, then commit. yes -> media.yaml, no -> media_rejected.yaml (never shown again).\n")
print(f"approved total {len(media)}, rejected total {len(rejected)}, still pending {len(keep)}")
