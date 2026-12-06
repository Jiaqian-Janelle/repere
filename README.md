# Repère website

Static site. Open `index.html` or serve the folder with GitHub Pages (Settings → Pages → `main` / root).

## Media

| Folder | What it holds |
|---|---|
| `media/gallery/` | Robots section clips, dark studio, no overlays. One `.mp4` and one poster `.jpg` per clip |
| `media/how/` | Research section clips with overlays (contacts, familiarity, events, memory, safety filter) |

All clips are MuJoCo simulations of MuJoCo Menagerie models, rendered at 1280×800, H.264. Grasps and pushes are checked frame by frame for interpenetration.

To add a clip to the Robots gallery, put `name.mp4` and `name.jpg` in `media/gallery/` and add one line to the `GAL` list in `index.html`.

## Market section

`data/market.json` holds every number in the Market section, each with its source, link and date. `market/market.js` renders it, with `market/snapshot.js` as the fallback copy. After editing the JSON, rebuild the fallback:

    python3 tools/apply_market.py . --snapshot-only

## Brand

`brand/` holds the Repère Robotics logos. Files ending in `_dark` are the same marks recoloured for the dark site (ink to warm white, navy and burgundy lightened for contrast). Favicons and the social image are linked in the page head.
