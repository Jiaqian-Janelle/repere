#!/usr/bin/env python3
"""Collect delivered clip slots into media/slots.json, the one file the page reads.

A slot is delivered when media/<dir>/<SLOT>.json, <SLOT>.mp4 and <SLOT>.jpg all exist
(G1, G2, ... in media/gallery; H1, H2, ... in media/how). <SLOT>_1920.mp4 is optional.

    python3 tools/build_slots.py [site_root]

Each SLOT.json: {"events":[{"t":seconds,"kind":"...","label":"..."}], "track":optional,
  "kind":"blueprint"|"result", "real":bool, "preliminary":bool,
  and for real footage "license", "attribution", "dataset_url"}.
Slots that would be mislabelled are refused: an unknown kind, or real footage without
attribution and license. Event times and labels are copied as they are, never edited.
"""
import json, re, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
out, problems = {}, []
for d, pat in (("gallery", r"G\d{1,2}"), ("how", r"H\d{1,2}")):
    folder = root / "media" / d
    for js in sorted(folder.glob("*.json")):
        slot = js.stem
        if not re.fullmatch(pat, slot):
            continue
        miss = [n for n in (f"{slot}.mp4", f"{slot}.jpg") if not (folder / n).exists()]
        if miss:
            problems.append(f"{d}/{slot}: missing {', '.join(miss)}"); continue
        try:
            m = json.loads(js.read_text())
        except Exception as e:
            problems.append(f"{d}/{slot}: bad JSON ({e})"); continue
        if not isinstance(m, dict):
            problems.append(f"{d}/{slot}: JSON must be an object"); continue
        if m.get("kind") not in (None, "blueprint", "result"):
            problems.append(f"{d}/{slot}: kind must be blueprint or result"); continue
        if m.get("real") is True and not (m.get("attribution") and m.get("license")):
            problems.append(f"{d}/{slot}: real footage needs attribution and license"); continue
        bad = [e for e in m.get("events", []) if not (isinstance(e, dict) and isinstance(e.get("t"), (int, float)) and e.get("label"))]
        if bad:
            problems.append(f"{d}/{slot}: {len(bad)} event(s) without numeric t and label"); continue
        m["hd"] = (folder / f"{slot}_1920.mp4").exists()
        out[slot] = m

(root / "media" / "slots.json").write_text(json.dumps({"slots": out}, indent=2, ensure_ascii=False) + "\n")
print(f"slots.json: {len(out)} slot(s): {', '.join(out) or 'none'}")
for p in problems:
    print("skipped", p)
sys.exit(1 if problems else 0)
