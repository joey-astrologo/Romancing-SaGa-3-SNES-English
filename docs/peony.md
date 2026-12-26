# Mikhail’s third-position battle menu

[Before and after](../work/peony/final/index.html) · [Remaining Japanese in this fight](../work/peony/final/index.html#remaining) · [Measurements](../work/peony/final/results.json) · [Original command work](fennel-rows.md)

In [Lotus](lotus.md), Katarina’s escape route exposed a second placement for Mikhail’s command list. He acts third on that route and second on Khalid’s. Lightspeed already supported both positions. Estoc and Snake Shot only supported the second. Peony extends the two entries using the existing Bold artwork and Steam titles. The field dialogue count stays at 601 records in 219 scripts.

| Command | Steam source | ROM pointer | Position | Row | Width |
|---|---|---|---|---|---|
| Estoc | Item 50 | FD:0410 | 155B | 1 | 31 px |
| Snake Shot | Skill 97 | FD:2B8A | 155B | 3 | 60 px |

## Cartridge

The event B4A reader now reads a 275-byte table at 68:9900. The thirteen original rows and all their masks are preserved. The last two groups trade places so Snake Shot’s two positions share an eight-bit lookup at offset 235. Its second record is at 253. A four-byte terminator follows. The patch checks the mirrored allocation and references, record lengths, title bytes, artwork, selector and old reader before writing. The game uses the same window, cursor, command order, cost and action data.

## Regression evidence

* The 30,977-frame power-on walk follows the hidden key route. The first change in a memory sample is at frame 22,291. Only the command lists change on screen. The new labels account for 346 pictures across seven appearances in the 8,449-frame fight. Both images reach victory on frame 30,240 and the speech on map 04F. The separate 34,700-frame power-on route to Pidona matches Lotus on every recorded work RAM hash and picture.
* Six paired Snes9x recordings compare 12,479 frames, including the winning battle. Five repeat the opening of that fight to check backing out one or two turns, switching panels, changing the selection and cancelling targeting. The verifier compares every changed picture against Bold, allows the original half-row reveal, and checks the exact positions of differing pixels and white ink during the eight sliding frames. The 16 appearances include repeated visits to the same turn. The turn owner, random cursor, party, bank 7F and control sequence agree. The video-time samples in bank 7E differ on 420 winning-route frames, including staging work and four samples outside the menu draws. Both recordings are pinned. The effect of the differences outside the menu draws is unresolved.
* The 76,480-frame Khalid walks agree on all 11,137 recorded pictures, all 68,481 turn records and the progression to B69. In 55 sampled work RAM images one stack byte at 1F5E holds a table index 18 or 36 bytes higher. All other sampled bytes match.
* The 29 assisted Mesen comparisons exercise all 13 old records, both new placements and 14 rejected inputs. The original 13 return on the same master clocks. Both new draws return on the same frames and scanlines as their Japanese controls. At C2:3817 Estoc returns 22 master clocks earlier and Snake Shot 50 earlier. The temporary accumulator differs inside the draw. Its low byte is zero after the postprocessor in both cases. The tests verify both 5,120-byte staging areas against the original plus the two expected strips. The rejected inputs preserve their tiles and return frames. Eight change clock readings by up to 670 master clocks and at most one scanline. The two artificial bank probes stop at C2:3813, before the FD-specific postprocessor.

These are private emulator results. The staged Juniper Events and Chervil images remain unchanged while the two Sorrel layout choices are pending.

## Reproduction

The image SHA-256 is `f1d0c168f911d9386fdbefc2ab40cbb002c2760dfcca2672db718e5eb93f4c0e`. Use `python3 -B -m tools.peony_check` to check the archived recordings and rebuild the report. Use `python3 -B -m unittest tests.test_peony tests.test_lotus tests.test_fennel_rows tests.test_cumin_progress` for regression tests. For new captures use a fresh path and retain the Lotus checkpoints.

```python
from tools import peony, peony_run, peony_clock
root = peony.ROOT / 'replay'
peony.record(root)
peony_run.record(root)
peony_clock.record(root / 'draws')
```
