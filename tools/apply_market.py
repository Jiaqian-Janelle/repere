#!/usr/bin/env python3
"""Install the live Market section into a Repère site folder, or refresh its snapshot.

    python3 tools/apply_market.py <site_dir>                  # install: copy files, patch index.html
    python3 tools/apply_market.py <site_dir> --snapshot-only  # only rebuild market/snapshot.js from data/market.json

Install does four things to <site_dir>/index.html and nothing else in it:
  1. replaces the <section id="market"> ... </section> block with market/section.html;
  2. removes the old Market styles (the <style> block that starts with .mk{) and the old
     PRICES / SIZES data lines and their two render lines, if they are still there;
  3. links market/market.css in <head>;
  4. loads market/snapshot.js and market/market.js before </body>.
Running it twice is safe. Standard library only.
"""
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent          # the package folder (or the site itself)
CSS_LINK = '<link rel="stylesheet" href="market/market.css">'
JS_TAGS = '<script src="market/snapshot.js"></script>\n<script src="market/atlas_snapshot.js"></script>\n<script src="market/market.js" defer></script>'


def build_snapshot(site: Path) -> None:
    data = json.loads((site / "data" / "market.json").read_text(encoding="utf-8"))
    if data.get("schema") != 1 or not data.get("cards"):
        sys.exit("data/market.json: expected schema 1 with at least one card")
    for c in data["cards"]:
        for part in (c.get("main"), c.get("viz")):
            if part and part.get("url") and not str(part["url"]).startswith("https://"):
                sys.exit(f"non-https url in card {c.get('key')}: {part['url']}")
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    (site / "market").mkdir(exist_ok=True)
    (site / "market" / "snapshot.js").write_text(
        "/* Generated from data/market.json; shown if the JSON cannot be loaded. */\n"
        f"window.REPERE_MARKET_SNAPSHOT={body};\n", encoding="utf-8")
    print("wrote market/snapshot.js (updated", data.get("updated"), ")")


def install(site: Path) -> None:
    idx = site / "index.html"
    s = idx.read_text(encoding="utf-8")

    # files
    (site / "market").mkdir(exist_ok=True)
    (site / "data").mkdir(exist_ok=True)
    for f in ("market.css", "market.js", "section.html"):
        if (HERE / "market" / f).resolve() != (site / "market" / f).resolve():
            shutil.copy(HERE / "market" / f, site / "market" / f)
    if not (site / "data" / "market.json").exists():
        shutil.copy(HERE / "data" / "market.json", site / "data" / "market.json")

    # 1. section
    a = s.find('<section id="market"')
    if a < 0:
        sys.exit('index.html has no <section id="market">; add one where the section should go, then rerun')
    b = s.index("</section>", a) + len("</section>")
    s = s[:a] + (HERE / "market" / "section.html").read_text(encoding="utf-8").strip() + s[b:]

    # 2. old styles and data
    a = s.find("<style>\n.mk{")
    if a >= 0:
        b = s.index("</style>", a) + len("</style>\n")
        s = s[:a] + s[b:]
    for pat in (r"^const PRICES=.*\n", r"^const SIZES=.*\n",
                r'^\$\("prices"\)\.innerHTML=.*\n', r'^\$\("sizes"\)\.innerHTML=.*\n'):
        s = re.sub(pat, "", s, flags=re.M)

    # 3. stylesheet
    if CSS_LINK not in s:
        s = s.replace("</head>", CSS_LINK + "\n</head>", 1)

    # 4. scripts
    if 'src="market/market.js"' not in s:
        i = s.rindex("</body>")
        s = s[:i] + JS_TAGS + "\n" + s[i:]

    idx.write_text(s, encoding="utf-8")
    print("patched", idx)
    build_snapshot(site)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    site = Path(sys.argv[1]).expanduser().resolve()
    if "--snapshot-only" in sys.argv:
        build_snapshot(site)
    else:
        install(site)
