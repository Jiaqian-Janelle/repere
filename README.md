# Repère website

Static site. Open `index.html` or serve the folder with GitHub Pages (Settings → Pages → `main` / root).

## Media

| Folder | What it holds |
|---|---|
| `media/gallery/` | Robots section clips, dark studio, no overlays. One `.mp4` and one poster `.jpg` per clip |
| `media/how/` | Research section clips with overlays (contacts, familiarity, events, memory, safety filter) |

All clips are MuJoCo simulations of MuJoCo Menagerie models, rendered at 1280×800, H.264. Grasps and pushes are checked frame by frame for interpenetration.

### Clip slots

Each clip has a slot: `G1`, `G2`, ... for the Robots gallery (`media/gallery/`) and `H1`–`H5` for How it works (`media/how/`). A delivered slot is four files:

| File | What it is |
|---|---|
| `SLOT.mp4` | 1280×800, H.264 |
| `SLOT_1920.mp4` | optional, used on wide or high-density screens |
| `SLOT.jpg` | poster, shown until the clip can play |
| `SLOT.json` | `{"events":[{"t","kind","label"}], "track"?, "kind":"blueprint"\|"result", "real", "preliminary", "license"?, "attribution"?, "dataset_url"?}` |

After copying the files, run

    python3 tools/build_slots.py

which writes `media/slots.json`, the one file the page reads. It refuses a slot with an unknown `kind`, or real footage without `attribution` and `license`. Until a slot is delivered, the page plays today's clip for it. Event labels are drawn over the video as small pills, timed by `t` in seconds; a `track` is drawn as a sparkline with a cursor.

Every slot clip carries a badge and a caption from its JSON: **Blueprint** (illustrative: open-dataset footage or a render, with attribution and licence for real footage) or **Preliminary result** (our own logged rollout). A blueprint clip is never labelled as a result.

To add a gallery clip, deliver its slot and add one line to the `GAL` list in `index.html` with its body (`arm bi hum mob quad drone`) and setting (`home factory logistics retail hospital agri construction aerial`). The body and setting filters show only what the gallery holds; after nine clips the rest sit behind a "Show all" button. Posters and videos load only near the screen and play only while in view.

## Market section

`data/market.json` holds every number in the Market section, each with its source, link and date. `market/market.js` renders it, with `market/snapshot.js` as the fallback copy. After editing the JSON, rebuild the fallback:

    python3 tools/apply_market.py . --snapshot-only

## Brand

`brand/` holds the Repère Robotics logos. Files ending in `_dark` are the same marks recoloured for the dark site (ink to warm white, navy and burgundy lightened for contrast). Favicons and the social image are linked in the page head.
