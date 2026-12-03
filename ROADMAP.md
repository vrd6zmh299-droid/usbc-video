# Roadmap

Positioning: a video review tool made for rowing, not a general sports app.
Coach's Eye was retired in 2022 and the general replacements do not know what a
catch is.

Constraints for every change: keep it a static site with no build step, keep
videos on the device, keep it working in Safari on iPadOS 16+ with Apple Pencil,
keep `index.html` working as a single file, and add tests in `tests/`.

## Done

- Clip library on the device, grouped by crew.
- Catch and finish markers: rate, drive, recovery, ratio; seat-by-seat catch timing.
- Side-by-side and overlay comparison, lined up at the catch.
- Voice-over recording of the screen with the coach's voice.

## Next

- Check on a real iPad with Apple Pencil: pressure, palm rejection, Safari's
  recorder for video export and voice-over, storage limits with long 4K clips.
- Show the stroke-rate numbers in exported videos and voice-overs.
- Share a clip with its drawings and markers to another coach's iPad (export and
  import one file containing video and notes).

## Later

- Drawings pinned to a frame or a range, as well as the clip-wide overlay.
- Body angles from on-device pose detection (layback, shins at the catch). Needs
  testing on side-on water footage before it is promised.
- Rate, split and GPS from the boat-mount phone app laid along the video timeline.
- Club colours as a theme file, for selling to other clubs.
