#!/usr/bin/env python3
"""Nightly: find new press mentions and queue them for approval.

Searches Google News RSS for a set of queries, drops anything already approved,
pending or rejected, scores relevance (to filter out other people called Nils Kok),
and appends candidates to data/media_pending.yaml with decision: pending.

Stdlib + pyyaml only.  python3 tools/news_watch.py
"""
import email.utils, hashlib, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
QUERIES = [
    ('"Nils Kok" Maastricht', "en"),
    ('"Nils Kok" real estate', "en"),
    ('"Nils Kok" GRESB OR "energy efficiency" OR "climate risk"', "en"),
    ('"Nils Kok" vastgoed OR woningmarkt OR energielabel OR hoogleraar', "nl"),
    ('"Nils Kok" Immobilien', "de"),
]
# Words that make it likely the article is about this Nils Kok.
CONTEXT = ["maastricht", "real estate", "vastgoed", "gresb", "geophy", "energy", "energie", "energielabel",
           "climate", "klimaat", "housing", "woning", "huizen", "property", "immobilien", "reit", "pension",
           "pensioen", "bpfbouw", "economist", "econoom", "hoogleraar", "professor", "ventilat", "flood", "overstroming"]
FEED = "https://news.google.com/rss/search?q={q}&hl={hl}&gl={gl}&ceid={gl}:{hl}"
LOCALE = {"en": ("en-US", "US"), "nl": ("nl", "NL"), "de": ("de", "DE")}


def load(name):
    p = DATA / name
    return (yaml.safe_load(p.read_text(encoding="utf-8")) or []) if p.exists() else []


def key(url, title):
    t = re.sub(r"\W+", " ", title.lower()).strip()
    return hashlib.sha1(t[:90].encode()).hexdigest()[:12]


def fetch(q, lang):
    hl, gl = LOCALE[lang]
    url = FEED.format(q=urllib.parse.quote(q), hl=hl, gl=gl)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (news-watch for nilskok site)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        src = it.find("source")
        outlet = src.text.strip() if src is not None and src.text else ""
        if outlet and title.endswith(" - " + outlet):
            title = title[: -len(outlet) - 3]
        pub = it.findtext("pubDate")
        date = email.utils.parsedate_to_datetime(pub).date().isoformat() if pub else None
        desc = re.sub("<[^>]+>", " ", it.findtext("description") or "")
        yield dict(date=date, outlet=outlet, title=title, url=(it.findtext("link") or "").strip(), lang=lang, snippet=desc[:300])


def score(item):
    text = f"{item['title']} {item['snippet']} {item['outlet']}".lower()
    return sum(w in text for w in CONTEXT)


def main():
    seen = {key(m.get("url", ""), m.get("title", "")) for f in ("media.yaml", "media_pending.yaml", "media_rejected.yaml") for m in load(f)}
    pending = load("media_pending.yaml")
    new = []
    for q, lang in QUERIES:
        try:
            for it in fetch(q, lang):
                k = key(it["url"], it["title"])
                if k in seen:
                    continue
                seen.add(k)
                it["relevance"] = score(it)
                it["decision"] = "pending"   # change to yes / no
                it["found_by"] = q
                new.append(it)
        except Exception as e:  # one failing query should not kill the run
            print(f"warn: {q}: {e}", file=sys.stderr)
    new.sort(key=lambda m: (-m["relevance"], m["date"] or ""), reverse=False)
    pending.extend(new)
    (DATA / "media_pending.yaml").write_text(
        "# Set decision to yes or no, then commit. yes -> media.yaml, no -> media_rejected.yaml (never shown again).\n"
        + yaml.safe_dump(pending, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    print(f"{len(new)} new candidates; {len(pending)} pending in total")


if __name__ == "__main__":
    main()
