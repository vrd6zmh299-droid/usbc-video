# Roadmap

Positioning: a video review tool made for rowing, not a general sports app.
Coach's Eye was retired in 2022 and the general replacements do not know what a
catch is.

Constraints for every change: keep it a static site with no build step, keep
videos on the device, keep it working in Safari on iPadOS 16+ with Apple Pencil,
keep `index.html` working as a single file, and add tests in `tests/`.

## Next

1. **Voice-over feedback.** Record the microphone while the coach scrubs, plays
   and draws; export one video of the session (picture, drawings as they appear,
   coach's voice). This was Coach's Eye's signature feature.
2. **Catch and finish markers.** Tap to mark catches and finishes on the timeline.
   Show stroke rate, drive:recovery ratio and, with one marker per seat, the frames
   between each seat's catch (crew synchronisation).
3. **Side-by-side compare.** Two clips side by side or overlaid, aligned at a
   chosen catch, stepping together frame by frame.
4. **Clip library.** Clips and their drawings saved on the iPad (IndexedDB),
   grouped by crew and date, reopened with one tap.

## Later

- Drawings pinned to a frame or a range, as well as the clip-wide overlay.
- Body angles from on-device pose detection (layback, shins at the catch). Needs
  testing on side-on water footage before it is promised.
- Rate, split and GPS from the boat-mount phone app laid along the video timeline.
- Club colours as a theme file, for selling to other clubs.
