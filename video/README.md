# Hemostat + Circulation video

Source scope: `../video-scope-bloodshot.md` (plain owner version).

## Blocker: not rendered in Bloodshot
Bloodshot was cloned from GitHub, but the cloned content failed an
execution-risk check. Running/building/installing it can run code, so it was
not executed. Adam approval is needed before processing that clone.
`bloodshot-src/` is untouched since clone.

## Closest render proof delivered
Own deterministic renderer (`render.py`, PIL + ffmpeg): frame is a pure
function of time. Same script, storyboard, captions, music bed, clamp click.
No voiceover: no TTS on this VM, and Adam voice/likeness needs his approval.
Captions carry the exact plain-owner script.

## Files
- `out/hemostat-hero-16x9.mp4` — 75s, 1280x720, h264+aac, 1.8MB
  sha256 027099db6871c9adfd756f7e245e673638cf612db8edc2db6b6c5784e768de6c
- `out/hemostat-hero-9x16.mp4` — 75s, 720x1280, 1.8MB
  sha256 ebed144575a215935664112bbe07cef5f77c5549cbe9fc6c2050851a0ae1b1fb
- `out/hemostat-cut30-16x9.mp4` — 30s, 1280x720, 826K
  sha256 efb271f725f554fcfc62e04e04768aef0762f20e384bb16d8a8c2969f5310758
- `out/hemostat-cut30-9x16.mp4` — 30s, 720x1280, 802K
  sha256 c13d63922e5ba3f574b0f3438e38ca4cfd53e140a92ddd87402f397d14abb32c
- `stills/` — hero frames at 5/14/24/36/50/60s + 9:16 cut frame, visually checked.

## Determinism check
`python3 render.py framehash` — frames at t=5/20/35/60 rendered twice,
byte-identical (sha256 match, True for all four).

## Re-render
`cd ~/workspace/hemostat/video && python3 render.py` (~2 min)

## Guardrails kept
No publish/send. No production-ready, audited-crypto, real-connector, or
live-robot claims. Robot shown as a possible job only. Clamp abstract, no gore.
