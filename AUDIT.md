# CV audit, January 2026 long CV

Found while converting the CV to data. Items marked *fixed* are corrected in `data/`; the rest need your input.
Entries with a `check:` field in the YAML point back to this list.

## Errors
1. *Fixed, verify.* "Corporate Governance and Performance: The REIT Effect" (Real Estate Economics 2010) is listed as volume 31(1). Volume 31 of REE is 2003; 2010 is volume 38. Changed to 38(1).
2. *Fixed.* PhD list has "Stefan Flager"; changed to Flagner.
3. *Fixed.* "Nature Communication" changed to Nature Communications; "Frontiers Psychology" to Frontiers in Psychology.
4. *Fixed.* Two titles had no closing quote (indoor CO2 paper, PNAS Nexus ventilation paper), so the CV formatting breaks there.
5. *Fixed.* Name spellings were inconsistent: Yonder/Yönder, Kuenn/Künn. Matthew Kahn appears both with and without the "E."

## Needs your input
6. "Stefany Moreno" (PhD student) and "Stefany Burbano" (coauthor, insurability paper): same person? Use one name.
7. "Ten Questions Concerning the Economics of Indoor Environmental Quality": the CV says "with Stefan Flagner et al." The full author list is needed.
8. Indoor CO2 paper: several coauthors are given by initials only.
9. "Big Data in Real Estate" (JPM 2017): the CV says only "Fall 2017"; volume and issue are missing.
10. Most articles from 2014 onward have no volume or issue, and no article has a DOI. On the site, titles link to a Google Scholar search until DOIs are added. This is the most visible gap.
11. GRESB, GeoPhy and bpfBOUW are not in the CV at all. Years and exact titles are needed (`data/career.yaml`).
12. There is no dated record of talks or moderation, including IPE. The CV has undated venue lists, with University of Michigan and NUS each listed twice. The Speaking page needs dated entries (`data/speaking.yaml`).
13. "Sustainable Building 2.0" conference: the year is ambiguous in the CV and was placed under 2019.
14. Links missing: LinkedIn, Google Scholar, SSRN, ORCID (`data/profile.yaml`).
15. Working papers have no PDF or SSRN links.

## Deliberate choices
- Phone numbers from the CV are not published on the site.
- The bio names your wife; the site version says "his wife and three children" without names. Change it back in `profile.yaml` if you want the names in.
