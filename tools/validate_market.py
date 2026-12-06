#!/usr/bin/env python3
"""Check data/market.json before it is published. Exit code 1 on any problem.

    python3 tools/validate_market.py [site_dir] [--previous old_market.json]

Rules: schema 1; updated is an ISO date not in the future; 4 cards and 3 signals;
every main figure and signal has a source and an https url; segment, if present,
has 1-3 cards; text fields have no HTML. With --previous, figures whose number
moved by more than 50% are listed as warnings (they still pass).
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith("--")]
site = Path(args[0] if args else ".")
d = json.loads((site / "data" / "market.json").read_text(encoding="utf-8"))
errors, warns = [], []

def need(cond, msg):
    if not cond:
        errors.append(msg)

def https(u):
    return isinstance(u, str) and u.startswith("https://")

def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, f"{path}[{i}]")
    elif isinstance(o, str):
        need(not re.search(r"<[a-zA-Z/!]", o), f"HTML in {path}")
        if path.endswith(".url"):
            need(https(o), f"non-https url at {path}")

need(d.get("schema") == 1, "schema must be 1")
try:
    day = dt.date.fromisoformat(d.get("updated", ""))
    need(day <= dt.date.today() + dt.timedelta(days=1), "updated is in the future")
except ValueError:
    errors.append("updated is not YYYY-MM-DD")
cards = d.get("cards") or []
need(len(cards) == 4, f"expected 4 cards, found {len(cards)}")
for c in cards + (d.get("segment") or {}).get("cards", []):
    m = c.get("main") or {}
    need(m.get("value") and m.get("label"), f"card {c.get('key')}: main value and label needed")
    need(m.get("source") and https(m.get("url")), f"card {c.get('key')}: main figure needs source and https url")
seg = d.get("segment")
if seg is not None:
    need(1 <= len(seg.get("cards") or []) <= 3, "segment needs 1-3 cards")
sig = d.get("signals") or []
need(len(sig) == 3, f"expected 3 signals, found {len(sig)}")
for i, g in enumerate(sig):
    need(g.get("text") and g.get("source") and https(g.get("url")), f"signal {i}: text, source and https url needed")
walk(d)

if "--previous" in sys.argv:
    prev = json.loads(Path(sys.argv[sys.argv.index("--previous") + 1]).read_text(encoding="utf-8"))
    def nums(doc):
        out = {}
        for c in doc.get("cards", []) + (doc.get("segment") or {}).get("cards", []):
            v = re.sub(r"[^0-9.]", "", str((c.get("main") or {}).get("value", "")))
            try:
                out[c.get("key")] = float(v)
            except ValueError:
                pass
        return out
    a, b = nums(prev), nums(d)
    for k in a.keys() & b.keys():
        if a[k] and abs(b[k] / a[k] - 1) > 0.5:
            warns.append(f"{k}: {a[k]} -> {b[k]} (more than 50% change; check the source)")

for w in warns:
    print("WARN", w)
for e in errors:
    print("ERROR", e)
print("OK" if not errors else f"{len(errors)} error(s)")
sys.exit(1 if errors else 0)
