"""Download photos that are referenced in data/*.yaml with a `src` URL but are not yet in assets/img.

Any mapping with both `file` and `src` keys counts. The image is saved as
assets/img/<file>-1000.jpg and <file>-2000.jpg (same bytes when the source is smaller than 2000 px).
Runs in GitHub Actions, where the network is available. Prints what it fetched.
"""
import pathlib
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"


def walk(node):
    if isinstance(node, dict):
        if "file" in node and "src" in node:
            yield node["file"], node["src"]
        for v in node.values():
            yield from walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v)


def main():
    fetched = 0
    for y in sorted((ROOT / "data").glob("*.yaml")):
        data = yaml.safe_load(y.read_text()) or {}
        for name, url in walk(data):
            small, big = IMG / f"{name}-1000.jpg", IMG / f"{name}-2000.jpg"
            if small.exists() and big.exists():
                continue
            req = urllib.request.Request(url, headers={"User-Agent": "nilskok-site build"})
            body = urllib.request.urlopen(req, timeout=30).read()
            for p in (small, big):
                if not p.exists():
                    p.write_bytes(body)
            print(f"fetched {name} ({len(body)//1024} KB) from {url}")
            fetched += 1
    print(f"{fetched} photo(s) fetched")


if __name__ == "__main__":
    main()
