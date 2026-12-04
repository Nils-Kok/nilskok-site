# nilskok site and academic repository

Everything on the site is generated from the YAML files in `data/`. Those files are the single source
of truth; the LaTeX CV, Pure exports and custom publication lists should be generated from the same
files later rather than edited separately.

## Files you edit

| File | What it holds |
|---|---|
| `data/profile.yaml` | Name, slogan, bios, links, research themes and their keywords |
| `data/publications.yaml` | Journal articles. Add `doi:` and the title links to the paper instead of a Scholar search |
| `data/working_papers.yaml` | Working papers. Change `stage:` and add a line to `status_history` when status changes; move to `publications.yaml` when accepted |
| `data/speaking.yaml` | Dated talks and moderation. Future dates show as "Upcoming" on the homepage |
| `data/media.yaml` | Approved press coverage |
| `data/media_pending.yaml` | Candidates found by the nightly news search, waiting for your yes/no |
| other `data/*.yaml` | Career, honours, teaching, PhD students, service, reports, Dutch policy writing |

Working-paper stages: `revise_resubmit`, `submitted`, `in_progress`, `permanent_wp`.
A paper's themes are assigned from title keywords in `profile.yaml`; override with `themes: [..]` on the paper.

## Press coverage

- **Automatic:** `.github/workflows/news-watch.yml` searches Google News nightly (English, Dutch and German
  queries) and keeps one pull request, "News candidates to review", up to date. In it, set each item's
  `decision:` to `yes` or `no` and merge. Rejected items are remembered and never suggested again.
- **By hand:** `python3 tools/add_media.py URL --outlet "..." --title "..." --date YYYY-MM-DD --lang nl`

## Build and publish

```
pip install pyyaml jinja2
python3 build.py          # output in _site/, open _site/index.html
```

Hosting: push this folder to a GitHub repository, enable Pages (Settings → Pages → Source: GitHub Actions)
and point your domain at it. `.github/workflows/deploy.yml` rebuilds on every change and once a day.
