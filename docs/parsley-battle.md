# Two party titles on Monika’s route

[Before and after gallery](../work/parsley-battle/proof/index.html) ·
[Measurements](../work/parsley-battle/proof/results.json)

The controller-only opening reaches two Japanese action titles at party position
`154C`. Both reuse existing Bold graphics. The private archive and the Japanese
SFC source confirm the spellings. The middle row is a previously translated
title, included as a control.

| Source | Skill | Steam title | Position | Visible frames | Margins in pixels |
|---|---:|---|---|---|---|
| FD:286A かすみ二段 | 17 | Artful Slash | 154C | 17801–17834 | 9 left, 10 right |
| FD:2CDE でたらめ矢 | 131 | Rapid Volley | 156A | 19865–19898 | 9 left, 9 right |
| FD:2860 なぎ払い | 16 | Knee Split | 154C | 22781–22814 | 3 left, 10 right |

The Knee Split margins are the same as [Basil’s title](basil-actions.md).
Their difference is below the approved ten-pixel threshold. Both new draws
use the original panel widths, with no exclamation mark.

## Scope of the changes

- Artful Slash follows the existing FD bank, origin and actor tests. The branch
  displacement at `5E:EA04` now points to `5E:EA17` in Sage’s padding. A source
  other than `286A` returns to `5E:EA14`. The new reader accepts only
  actor `154C` and width 5. Further rejections go to `5E:DB6D`.
- Knee Split follows the prior source, bank, origin and four-cell tests.
  The displacement at `5E:D929` points to `5E:D931`. A position other than
  `154C` continues at `5E:D92D`.
- The readers occupy `60:EA00–EA62` and `60:EB60–EBBB`. The builder verifies
  the original mirror, checks for existing long addresses in the new storage,
  pins the established graphics and dispatcher bytes to Parsley, and verifies
  the local Steam mapping. It preserves all Rapid Volley edits.
- Both readers skip the leading one-byte kana, draw the trailing characters with
  the original routine, restore the cursor and counter, and transfer the existing
  title tiles. The two delays were calibrated separately on snapshots of the
  ordinary opening. Verification uses new cold runs without snapshot injection.

## What the recordings establish

The separate trial on Parsley `01f462ea` has SHA-256
`9d0c0ee244f5fa2ae2eb2b12185737e3e6f73f30caeed852d5cbd31ebca6f04b`.
Each side runs Monika, Sarah and Ellen in Snes9x through frame 37000. The
107,190 sampled party states, inputs, RNG and ordinary campaign logs agree.
All 119 extra campaign pictures on the eight-W name routes match Parsley,
along with their compressed state and trace data.

Of 84,903 observed video frames, 68 differ. Every difference stays inside the
two intended title rectangles. The verifier checks the full foreground and
outline of both titles and of the intervening Rapid Volley. Ellen and Sarah’s
recordings, including both Rapid Volley draws and Sarah’s acquisition, match
the prior trial. Monika’s nine CPU and sound snapshots match after accounting
for the verified graphics and stack bytes.

The renderer is at a different instruction at the frame 17798 and 22778
interrupts. On frame 22778 the scroll word at `1920` already holds `FF68`.
The original reaches that same value at frame 22779. The screen stays
identical until frame 22781. Work RAM differs on frames 17798–18176 and
22778–22813. The verifier checks the exact changed addresses and bytes on
330 detailed samples and requires any remaining stale stack and tile data to
match prior changes while every other byte agrees. No differences remain at
the endpoint. Rejected calls can take additional comparison instructions.
The checks cover the recorded openings, without making a timing guarantee
for every unobserved encounter.

## Reproduction

Use the private workspace with the earlier Parsley and Rapid Volley recordings.

```python
from tools import parsley_battle as battle

battle.standalone()
trial = battle.apply(control)
battle.replay(root, control, trial, workers=2)
battle.verify(root, control, trial, write=True)
```

For a new joined cartridge, supply the image without the two positions as
`control` and a fresh recording directory as `root`. Subsequent calls omit
`write=True` and check the saved gallery and measurement report. The independent
wide-name helper is `battle.wide(camp_root, trial)`. Existing joined camp
recordings can go directly to `battle.verify_wide(camp_root, trial)`.

Run `python3 -B -m unittest tests.test_parsley_battle` for the dispatcher,
storage, lettering, timeline and replay tests.
