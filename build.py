#!/usr/bin/env python3
"""Build the static site from data/*.yaml into _site/.

    python3 build.py            # writes _site/
Requires: pyyaml, jinja2
"""
import datetime as dt, json, re, shutil, urllib.parse
from pathlib import Path
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
D = {p.stem: yaml.safe_load(p.read_text(encoding="utf-8")) for p in (ROOT / "data").glob("*.yaml")}
TODAY = dt.date.today()

STAGES = {
    "published": "Published",
    "revise_resubmit": "Revise & resubmit",
    "submitted": "Under review",
    "working_paper": "Working paper",
    "in_progress": "Work in progress",
    "permanent_wp": "Working paper",
}
LABELS = ["A", "B", "C", "D", "E"]


def themes_for(title, explicit=None):
    if explicit:
        return explicit
    t = title.lower()
    hits = [th["name"] for th in D["profile"]["research_themes"] if any(k in t for k in th["keywords"])]
    return hits or ["Institutional real estate investment"]


def scholar(title):
    return "https://scholar.google.com/scholar?q=" + urllib.parse.quote(f'"{title}"')


def authors_line(co):
    co = [c for c in (co or []) if c]
    if not co:
        return ""
    if len(co) == 1:
        return "with " + co[0]
    return "with " + ", ".join(co[:-1]) + (" " if co[-1] == "et al." else " and ") + co[-1]


# ---- unify papers -------------------------------------------------------
papers = []
for p in D["publications"]:
    papers.append(dict(id=p["id"], title=p["title"], year=p["year"] or "Forthcoming", venue=p["journal"], volume=p.get("volume"),
                       stage="published", forthcoming=p.get("status") == "forthcoming", authors=authors_line(p["coauthors"]), doi=p.get("doi"),
                       pdf=p.get("pdf"), themes=themes_for(p["title"], p.get("themes")), kind="article"))
for w in D["working_papers"]:
    venue = w.get("series") or w.get("target_journal")
    papers.append(dict(id=w["id"], title=w["title"], year=w.get("year"), venue=venue, volume=None,
                       stage=w["stage"], round=w.get("round"), authors=authors_line(w["coauthors"]),
                       doi=None, pdf=w.get("pdf"), ssrn=w.get("ssrn"), url=w.get("url"),
                       themes=themes_for(w["title"], w.get("themes")), kind="working"))
for c in D["book_chapters"]:
    papers.append(dict(id=c["id"], title=c["title"], year=int(c["year"]), venue=c["book"], volume=None,
                       stage="published", authors=authors_line(c["coauthors"]), themes=themes_for(c["title"]),
                       kind="chapter", publisher=c.get("publisher"), editors=c.get("editors")))
for p in papers:
    p["link"] = (f"https://doi.org/{p['doi']}" if p.get("doi") else p.get("pdf") or p.get("ssrn") or p.get("url") or None)
    p["link_label"] = "DOI" if p.get("doi") else ("PDF" if p.get("pdf") else ("SSRN" if p.get("ssrn") else ("Link" if p.get("url") else None)))
    p["stage_label"] = STAGES[p["stage"]]

themes = []
counted = sorted(((sum(th["name"] in p["themes"] for p in papers), th) for th in D["profile"]["research_themes"]), key=lambda x: -x[0])
for i, (n, th) in enumerate(counted):  # longest bar gets label A, like an energy label
    themes.append(dict(th, count=n, label=LABELS[i], slug=re.sub(r"[^a-z]+", "-", th["name"].lower()).strip("-")))
mx = max(t["count"] for t in themes)
for t in themes:
    t["pct"] = round(45 + 55 * t["count"] / mx)

media = sorted(D.get("media") or [], key=lambda m: str(m["date"]), reverse=True)
eng = D["speaking"]["engagements"]
upcoming = sorted([e for e in eng if e.get("date") and dt.date.fromisoformat(str(e["date"])) >= TODAY], key=lambda e: str(e["date"]))
past = sorted([e for e in eng if e.get("date") and dt.date.fromisoformat(str(e["date"])) < TODAY], key=lambda e: str(e["date"]), reverse=True)

# ---- weekly research spotlight ----------------------------------------
RH = D.get("research_header") or {}
_q = RH.get("queue") or []
if RH.get("pin"):
    _pick = next((q for q in _q if q["id"] == RH["pin"]), {"id": RH["pin"]})
elif _q:
    _weeks = max(0, (TODAY - dt.date.fromisoformat(str(RH["start_week"]))).days // 7)
    _pick = _q[_weeks % len(_q)]
else:
    _pick = {"id": None}
SPOT = next((p for p in papers if p["id"] == _pick["id"]), None)
SPOT_NOTE = _pick.get("note")
SPOT_SUMMARY = _pick.get("summary")

_dated = [dict(e, upcoming=dt.date.fromisoformat(str(e["date"])) >= TODAY) for e in eng if e.get("date")]
recent_events = sorted(_dated, key=lambda e: str(e["date"]), reverse=True)[:3]
_mp = [dict(m, kind="coverage", sort=str(m["date"])) for m in media] + \
      [dict(title=p["title"], url=p.get("url") or "https://esb.nu/?s=" + urllib.parse.quote(p["title"]), date=str(p["year"]),
            outlet=("ESB" if "Economisch" in p.get("outlet", "") else p.get("outlet")), lang="nl", kind="policy", sort=str(p.get("date") or f'{p["year"]}-01-01'))
       for p in D["popular"]]
recent_mp = sorted(_mp, key=lambda m: m["sort"], reverse=True)[:3]

import hashlib
ASSET_V = {f: hashlib.md5(open(f'assets/{f}','rb').read()).hexdigest()[:8] for f in ('site.css','research.js')}

ctx = dict(
    ASSET_V=ASSET_V,
    P=D["profile"], career=D["career"], honors=D["honors"], teaching=D["teaching"], speaking=D["speaking"],
    service=D["service"], reports=D["reports"], popular=D["popular"], papers=papers, themes=themes,
    published=sorted([p for p in papers if p["kind"] == "article"], key=lambda p: (not p.get("forthcoming"), -(p["year"] if isinstance(p["year"], int) else 9999))),
    working=[p for p in papers if p["kind"] == "working"], chapters=[p for p in papers if p["kind"] == "chapter"],
    media=media, upcoming=upcoming, past=past, stages=STAGES, year=TODAY.year,
    papers_json=json.dumps([{k: p.get(k) for k in ("id", "title", "year", "venue", "volume", "stage", "round", "stage_label", "authors", "themes", "link", "link_label", "kind")} for p in papers], ensure_ascii=False),
    built=TODAY.isoformat(), MH=D.get("media_header"), SPOT=SPOT, SPOT_NOTE=SPOT_NOTE, SPOT_SUMMARY=SPOT_SUMMARY, recent_events=recent_events, recent_mp=recent_mp,
)

env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape())
def _fmt_date(v):
    s = str(v or "")
    if len(s) == 7:                                   # YYYY-MM: day unknown
        return dt.date.fromisoformat(s + "-01").strftime("%b %Y")
    return dt.date.fromisoformat(s).strftime("%-d %b %Y") if s else ""
env.filters["d"] = _fmt_date
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
shutil.copytree(ROOT / "assets", OUT / "assets")
for page in ["index", "research", "teaching", "speaking", "about", "media", "contact"]:
    html = env.get_template(f"{page}.html").render(page=page, **ctx)
    (OUT / f"{page}.html").write_text(html, encoding="utf-8")
print(f"Built {len(papers)} papers, {len(media)} media items, {len(eng)} engagements -> {OUT}")
