# Rapid Volley in the companion openings

The [Parsley comparison](../work/parsley/battle/index.html) shows the two new
battle titles and one mastery notice. It also includes the already translated
title during Monika’s opening as a control. The [isolated comparison](../work/oregano-battle/proof/index.html)
uses Marjoram. Both galleries use Snes9x captures from power-on with ordinary
controller input and the name Luna.

| Opening | What appears | Visible frames, inclusive | Changed frames |
|---|---|---|---:|
| Ellen | Rapid Volley | 19635–19668 | 34 |
| Sarah | Rapid Volley | 15262–15295 | 34 |
| Sarah | You acquire Rapid Volley! | 24890–24933 | 44 |
| Monika | Rapid Volley | 19865–19898 | 0 |

## Wording, placement and dispatch

The private archive and SFC skill slot 131 agree on でたらめ矢. The English
archive calls it Rapid Volley. System line 342 provides the acquisition text.
Both title positions reuse the 80-pixel Bold image at `5E:66A0` with nine
pixels on each side. The existing victory style puts one clear pixel before
the exclamation mark. The initial partial draw and subsequent fade remain
visible on their original frames.

The matched `X=$2CDE` action branch at `5E:62E1` enters `60:D200`. It checks
the FD source bank, origin `0105`, width 5, and party position `1579` or
`156A`. Other calls restore the saved accumulator and flags and continue
at `5E:6216`. The two positions have separate timing pads. Each skips the
first one-byte kana, runs the native draw on the remainder, restores the
cursor and transfers the title strips.

The acquisition path follows Fennel’s existing notice guards and the Knee
Split test. The branch at `5E:EE72` reaches a skill ID and width check at
`5E:EEC8`. Only ID `83` hex and width 7 enter the transfer via `5E:F810`.
Both rejection branches rejoin `5E:EE67`. The notice reuses the first line
of the prior graphic and draws a new second line at the normal pitch.

The new bank 60 areas are `D200–D2FF`, `D380–D5BF` and `D608–D67F`. These
avoid the source reference at `D30F`. The builder checks the reader, both
copies of each new area against the original mirror, the overwritten hook
bytes, known destinations, long jumps and calls, and the source text.

## Evidence and limits

Across each three-route pair, 107,190 party records and all recorded inputs,
inventory, RNG, route traces and normal campaign pictures agree. Of 84,903
paired video frames from 8700 through 37000, only the 112 frames listed above
differ. The verifier checks 440 raw screen and work RAM pairs, the character
masks and outlines, and every pixel outside the title windows. At 12
checkpoints the serialized CPU and sound sections agree, and any video RAM
changes correspond to the changed title strips.

The live renderer does interrupt at a different instruction on Ellen frame
19632, Sarah frames 15259, 24887 and 24888, and Monika frame 19862. The
verifier pins those observations. Work RAM differs on Ellen frames
19632–20089, Sarah frames 15259–16008 and 24887–37000, and Monika frames
19862–20666. The checks pin the exact drawing and stack changes, then compare
every other byte by hash and permit only previously observed residual changes
to persist. Sarah ends with 441 stale title and stack bytes. Ellen and Monika
end with none. These results establish the measured openings through frame
37000. They do not establish every party order or later use of the renderer.

A separate check against Oregano covers the three ordinary opening
recordings and both keyboard cases (Luna and WWWWWWWW) for each character.
All nine compressed party recordings, route traces, core metadata, available
dialogue logs and 369 campaign pictures agree byte for byte. These campaign
screenshots are separate from the frame-by-frame title comparisons.

Monika’s other action readings at position `154C` include Artful Slash
(`FD:286A`) at 17820 and Knee Split (`FD:2860`) at 22800. Those positions
remain separate leads.

## Recheck

Use the private workspace that contains the ROMs, SQLite archive and captures.

```python
from tools import oregano_battle as battle, oregano_battle_routes as routes, parsley

battle.standalone()
battle.parsley()
routes.all_routes()
```

The combined control is `parsley.read('story')` with SHA-256 beginning
`22282c25`. The trial is `parsley.read()` beginning `01f462ea`. On a new
directory, use `battle.replay(root, control, trial)` and then
`battle.verify(root, control, trial, write=True)` to capture and build a
gallery. The verifier also requires the isolated Marjoram evidence. For
each combined side it checks the corresponding isolated traces, state,
timing, video and memory records. Subsequent calls omit `write=True` and
verify the existing gallery and report.

The separate `routes.verify(folder)` accepts a Parsley route directory or
one of the two camp keyboard runs per character. It pins the Oregano
manifest for each relative path and compares all recorded pictures,
compressed state, metadata and traces. Run the focused tests with
`python3 -B -m unittest tests.test_oregano_battle`.
