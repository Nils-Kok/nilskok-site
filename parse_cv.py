"""One-off: parse CV plain text (pandoc output) into YAML seed files.
Usage: python3 parse_cv.py cv.txt outdir
"""
import re, sys, yaml, os

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
lines = [l.strip() for l in open(src, encoding="utf-8") if l.strip()]

def section(start, end):
    i = lines.index(start) + 1
    j = lines.index(end)
    return lines[i:j]

Q = "‘’'\""

def split_title(s):
    # title is between first ‘ and the closing ’ (with or without comma) / ?
    s = s.strip()
    m = re.match(r"^[‘'](.+?)(?:,?’|\?’|’,|,’)\s*,?\s*(.*)$", s)
    if m:
        t = m.group(1).rstrip(",")
        if s[len(m.group(1)) + 1] == "?" if len(s) > len(m.group(1)) + 1 else False:
            t += "?"
        return t, m.group(2)
    return None, s

def parse_authors(s):
    s = s.strip().rstrip(".").strip()
    s = re.sub(r"^with\s+", "", s)
    s = s.replace(", and ", ", ").replace(" and ", ", ").replace(" & ", ", ")
    return [a.strip() for a in s.split(",") if a.strip()]

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60]

# ---------- journal articles ----------
pubs = []
for l in section("International Academic Publications", "Working Papers (R&R)"):
    title, rest = split_title(l)
    m = re.match(r"^(?:(\d{4}),\s*)?(.*?)(?:,\s*)?with\s+(.*)$", rest)
    year, venue, auth = (m.group(1), m.group(2), m.group(3)) if m else (None, rest, "")
    if not year:
        y = re.search(r"(\d{4})", rest); year = y.group(1) if y else None
        venue = re.sub(r"\b\d{4}\b,?", "", venue).strip(" ,")
    vol = None
    vm = re.match(r"^(.*?),\s*(\d+\s*(?:\([^)]*\))?|Fall 2017)$", venue.strip(" ,"))
    if vm:
        venue, vol = vm.group(1), vm.group(2)
    pubs.append(dict(id=slug(title or l), title=title, year=int(year) if year else None,
                     journal=venue.strip(" ,"), volume=vol, coauthors=parse_authors(auth),
                     status="published", doi=None, pdf=None, raw=l))

# ---------- working papers ----------
wps = []
for hdr, nxt, stage in [("Working Papers (R&R)", "Working Papers (Submitted)", "revise_resubmit"),
                        ("Working Papers (Submitted)", "Working Papers (In Progress)", "submitted"),
                        ("Working Papers (In Progress)", "Working Papers (Permanent Working Papers)", "in_progress"),
                        ("Working Papers (Permanent Working Papers)", "Book Chapters", "permanent_wp")]:
    for l in section(hdr, nxt):
        title, rest = split_title(l)
        m = re.match(r"^(.*?)\s*,?\s*with\s+(.*)$", rest)
        note, auth = (m.group(1), m.group(2)) if m else (rest, "")
        target = None
        tm = re.search(r"(?:R&R in|submitted to)\s+(?:the\s+)?(.*)$", note.strip(" ,"))
        if tm: target = tm.group(1).strip(" ,")
        wps.append(dict(id=slug(title), title=title, stage=stage, target_journal=target,
                        note=note.strip(" ,") or None, coauthors=parse_authors(auth),
                        pdf=None, ssrn=None, raw=l))

def simple(hdr, nxt):
    res = []
    for l in section(hdr, nxt):
        title, rest = split_title(l)
        y = re.search(r"(\d{4}(?:-now)?)", rest)
        auth = re.search(r"with\s+(.*?)(?:\.|,\s*in\s|$)", rest)
        res.append(dict(id=slug(title or l), title=title, year=y.group(1) if y else None,
                        coauthors=parse_authors(auth.group(1)) if auth else [], raw=l))
    return res

chapters = simple("Book Chapters", "Research Reports")
reports = simple("Research Reports", "Selection of Popular Publications")
popular = simple("Selection of Popular Publications", "Selection of Academic Presentations and Speeches")

for name, data in [("publications", pubs), ("working_papers", wps), ("book_chapters", chapters),
                   ("reports", reports), ("popular", popular)]:
    with open(f"{out}/{name}.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False, width=200)
    print(name, len(data))
