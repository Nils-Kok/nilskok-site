#!/usr/bin/env python3
"""Add one coverage item by hand.

python3 tools/add_media.py URL --outlet "Het Financieele Dagblad" --title "..." --date 2025-03-04 [--lang nl] [--type interview]
Title and date are read from the page's metadata when not given (needs network).
"""
import argparse, re, urllib.request, datetime as dt
from pathlib import Path
import yaml

DATA = Path(__file__).resolve().parent.parent / "data"
a = argparse.ArgumentParser()
a.add_argument("url"); a.add_argument("--outlet"); a.add_argument("--title"); a.add_argument("--date")
a.add_argument("--lang", default="en"); a.add_argument("--type", default="article"); a.add_argument("--related")
args = a.parse_args()

def meta(html, *names):
    for n in names:
        m = re.search(rf'<meta[^>]+(?:property|name)=["\']{n}["\'][^>]+content=["\']([^"\']+)', html, re.I)
        if m: return m.group(1).strip()

if not (args.title and args.date and args.outlet):
    html = urllib.request.urlopen(urllib.request.Request(args.url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "ignore")
    args.title = args.title or meta(html, "og:title", "twitter:title")
    args.outlet = args.outlet or meta(html, "og:site_name")
    d = meta(html, "article:published_time", "date", "pubdate")
    args.date = args.date or (d[:10] if d else dt.date.today().isoformat())

p = DATA / "media.yaml"
media = yaml.safe_load(p.read_text(encoding="utf-8")) or []
item = {k: v for k, v in dict(date=args.date, outlet=args.outlet, title=args.title, url=args.url, lang=args.lang, type=args.type, related=args.related).items() if v}
media.append(item); media.sort(key=lambda m: str(m.get("date")), reverse=True)
p.write_text("# Approved coverage. Edit freely.\n" + yaml.safe_dump(media, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
print("added:", item)
