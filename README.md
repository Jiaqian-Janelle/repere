# Repère — project site

A static page (`index.html`) with no build step. To publish it on GitHub Pages: Settings → Pages → Deploy from branch → `main` / root.

Each video slot plays the file at its path. If that file is missing, the slot shows a preview still with its red box, or, in the Demonstrations grid, the tile is hidden. To make a video go live, drop the file at its path and push. On screens narrower than 700 px the page first tries `<name>_720.mp4`.

| Section | File |
|---|---|
| Hero film | `media/hero_overview.mp4` |
| Mission · DEMAND | `media/demand_failure_moment.mp4` |
| Mission · SEER | `media/seer_event_vs_clock.mp4` |
| Demonstrations | `media/demos/robomimic_square_success.mp4`, `robomimic_square_failure.mp4`, `robocasa_success.mp4`, `robocasa_failure.mp4`, `seer_libero_seer.mp4`, `seer_libero_periodic.mp4`, `seer_robomme_seer.mp4`, `seer_robomme_periodic.mp4` |

The slot files from the H200 export (`rollout-media/web/slots/`) map one to one: `demand_failure_moment.mp4` and `seer_event_vs_clock.mp4` go to `media/`, and the eight demonstration slot clips go to `media/demos/`. Each has a `_720.mp4` copy.

To add, rename or reorder a demonstration tile, edit the `DEMOS` list near the end of `index.html`. The red boxes in real clips are drawn into the video from the export's per-frame boxes. The CSS boxes in `DEMOS` apply only to the preview stills.

Every clip is a simulation, and is labelled as one. Showcase clips are curated, and no number on the page is computed from them: the numbers come from the papers. Keep videos small, at most about 8 MB at 1080p and 4 MB at 720p.
