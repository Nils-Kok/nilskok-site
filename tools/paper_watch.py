#!/usr/bin/env python3
"""Nightly: find new papers by Nils Kok in Crossref and queue them for review.

Looks up recent Crossref records with an author named Nils Kok (journal articles,
SSRN/NBER working papers, chapters), drops DOIs the site already lists or that were
rejected before, scores how likely each record is ours (known coauthors, topic words),
and flags records whose title matches a working paper on the site (a published version).

Results go to data/papers_pending.yaml with decision: pending. Nothing is published
automatically: approved papers are added to publications.yaml / working_papers.yaml by hand.

Stdlib + pyyaml only.  python3 tools/paper_watch.py
"""
import datetime as dt, json, re, sys, urllib.parse, urllib.request
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
API = "https://api.crossref.org/works"
MAILTO = "site@nilskok.com"           # Crossref "polite pool" contact
LOOKBACK_DAYS = 400                   # first runs catch up on the past year; later runs only add new DOIs
TOPIC = ["real estate", "housing", "building", "energy", "climate", "flood", "ventilation", "indoor", "pension",
         "reit", "property", "mortgage", "solar", "insulation", "green", "sustainab", "office", "rent", "school",
         "infrastructure", "real assets", "carbon", "label"]
HEAD = ("# New papers found in Crossref. Set decision to yes or no.\n"
        "# yes: add it to the site (publications.yaml or working_papers.yaml); no: never suggested again.\n")


def load(name):
    p = DATA / name
    return (yaml.safe_load(p.read_text(encoding="utf-8")) or []) if p.exists() else []


def norm(t):
    return re.sub(r"[^a-z0-9 ]+", " ", (t or "").lower()).split()


def same_title(a, b):
    a, b = set(norm(a)), set(norm(b))
    return bool(a and b) and len(a & b) / max(len(a), len(b)) >= 0.8


def doi_of(s):
    m = re.search(r"10\.\d{4,9}/\S+", s or "")
    if m:
        return m.group(0).rstrip(").,").lower()
    m = re.search(r"ssrn\.com/.*abstract_id=(\d+)", s or "")      # SSRN abstract page -> its DOI
    return f"10.2139/ssrn.{m.group(1)}" if m else None


def fetch():
    since = (dt.date.today() - dt.timedelta(days=LOOKBACK_DAYS)).isoformat()
    params = {"query.author": "Nils Kok", "filter": f"from-created-date:{since}", "rows": "100", "mailto": MAILTO}
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": f"nilskok-site paper-watch (mailto:{MAILTO})"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["message"]["items"]


def is_nils_kok(a):
    return (a.get("family") or "").strip().lower() == "kok" and (a.get("given") or "").strip().lower().startswith("n")


def main(items=None):
    pubs, wps = load("publications.yaml"), load("working_papers.yaml")
    pending, rejected = load("papers_pending.yaml"), load("papers_rejected.yaml")
    known = {(p.get("doi") or "").lower() for p in pubs} | {doi_of(w.get("url")) for w in wps}
    known |= {(x.get("doi") or "").lower() for x in pending + rejected}
    known.discard(None); known.discard("")
    pub_titles = [p.get("title") for p in pubs]
    coauthors = {n.split()[-1].lower() for p in pubs + wps for n in (p.get("coauthors") or []) if isinstance(n, str) and n.split()}

    if items is None:
        try:
            items = fetch()
        except Exception as e:
            body = getattr(e, "read", lambda: b"")()[:300]
            print(f"warn: crossref: {e} {body!r}", file=sys.stderr)
            items = []
    new = []
    for it in items:
        doi = (it.get("DOI") or "").lower()
        authors = it.get("author") or []
        if not doi or doi in known or not any(is_nils_kok(a) for a in authors):
            continue
        title = re.sub(r"&amp;nbsp;|&nbsp;|\s+", " ", " ".join(it.get("title") or [])).strip()
        if not title or any(same_title(title, t) for t in pub_titles):
            continue                                    # already on the site under another DOI
        others = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in authors if not is_nils_kok(a)]
        shared = sorted({a.get("family", "") for a in authors if (a.get("family") or "").lower() in coauthors})
        text = title.lower()
        rel = 2 * len(shared) + sum(w in text for w in TOPIC)
        if rel == 0:
            continue                                    # no known coauthor, no topic word: another Nils Kok
        venue = " ".join(it.get("container-title") or []) or it.get("publisher") or (it.get("institution") or [{}])[0].get("name", "")
        created = (it.get("created") or {}).get("date-time", "")[:10]
        match = next((w.get("title") for w in wps if same_title(title, w.get("title"))), None)
        new.append({k: v for k, v in dict(
            title=title, doi=doi, url=f"https://doi.org/{doi}", venue=venue, type=it.get("type"), date=created,
            coauthors=others, known_coauthors=shared or None, relevance=rel,
            published_version_of=match, decision="pending").items() if v not in (None, "", [])})
        known.add(doi)
    new.sort(key=lambda p: -p["relevance"])
    pending.extend(new)
    (DATA / "papers_pending.yaml").write_text(HEAD + yaml.safe_dump(pending, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    print(f"{len(new)} new paper candidates; {len(pending)} pending in total")


if __name__ == "__main__":
    main()
