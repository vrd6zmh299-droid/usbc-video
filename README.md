# USBC Video Analysis

Frame-by-frame video review for rowing coaches, built for iPad and Apple Pencil.
Load a clip from Photos, scrub it frame by frame, draw lines, freehand and angles on
top, and export a still or a video with the drawings baked in.

Everything runs in the browser. Videos never leave the device: there is no server
and no account.

## Use it

Open the hosted link in Safari on the iPad, then Share → Add to Home Screen.
After the first visit it opens offline.

## Host it

The app is static files, so any static host works.

- **GitHub Pages:** Settings → Pages → Deploy from a branch → `main` / root.
  On a free GitHub plan the repository must be public for Pages to work.
- **Netlify or Cloudflare Pages:** connect this repository (private is fine),
  no build command, publish directory `/`.

Bump `VERSION` in `sw.js` when you add or rename files, so iPads pick up the change.

## Files

| File | What it is |
|---|---|
| `index.html` | The whole app: markup, styles and script. The data model is documented at the top of the script. |
| `sw.js` | Offline cache. Serves the app instantly and updates it in the background. |
| `manifest.webmanifest`, `icons/` | Home-screen name and icons. |
| `tests/` | Browser tests (Playwright). |
| `ROADMAP.md` | Planned features, written so it can be handed to Claude Code as a brief. |

## Tests

```sh
pip install playwright && python3 -m playwright install chromium
sh tests/make_samples.sh          # needs ffmpeg
for t in t1 t2 t3 t4 t5_offline; do python3 tests/$t.py; done
```

The tests drive the app in headless Chrome with simulated pen, touch and mouse
input. They cannot cover Safari-only behaviour or real Apple Pencil pressure, so
check those on an iPad before a release.
