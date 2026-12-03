# USBC Video Analysis

Frame-by-frame video review for rowing coaches, built for iPad and Apple Pencil.

- **Review:** load a clip from Photos, scrub it frame by frame, draw freehand,
  lines and measured angles on top, zoom in to 500%.
- **Clip library:** add many videos at once; clips, drawings and markers stay on
  the iPad, grouped by crew.
- **Catch and finish markers:** stroke rate, drive, recovery and ratio per stroke;
  seat-by-seat catch timing in frames and milliseconds; a footage-speed setting
  for slow-motion clips.
- **Compare:** two clips side by side or overlaid, each with its own timeline.
  Clip A's timeline moves both, clip B's moves B alone; each clip keeps its own
  markers, and the two line up at the catch.
- **Marker pins:** hold a pin on the timeline to drag it to the right frame, or
  drag it up off the timeline to delete it.
- **Voice-over:** record what is on screen with your voice, as one video for the
  athlete.
- **Export:** a still at full resolution, a video with the drawings baked in, or
  the drawings and markers as a file.

Everything runs in the browser. Videos never leave the device: there is no server
and no account.

## Use it

Open the hosted link in Safari on the iPad, then Share → Add to Home Screen.
After the first visit it opens offline.

Voice-over needs the microphone, which only works when the app is opened from
its own link (GitHub Pages, Netlify), not inside another app's frame.

Fingers draw until an Apple Pencil is used; after that fingers move and zoom.
The hand button in the toolbar switches finger drawing on or off.

Shortcuts with a keyboard: Space play/pause, ←/→ one frame (Shift for 10),
C catch, F finish, D/L/A/E tools, Cmd/Ctrl+Z undo.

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
for t in t1 t2 t3 t4 t5_offline t6_library t7_markers t8_compare t9_voiceover; do python3 tests/$t.py; done
```

The tests drive the app in headless Chrome with simulated pen, touch and mouse
input. They cannot cover Safari-only behaviour or real Apple Pencil pressure, so
check those on an iPad before a release.
