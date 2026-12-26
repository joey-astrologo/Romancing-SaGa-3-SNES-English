# Robin’s turn in Yarmouth

[Side-by-side controller captures](../work/verbena-speed/index.html) · [Measurements](../work/verbena-speed/results.json)

## The upper title

Frame 53,132 on Thomas’s Yarmouth route is Robin’s **Lightspeed** action title. Earlier notes described it as a bubble. Robin is actor `155B` at event `0B3C` with source `FD:2B6C` and origin `0105`, using the upper panel for nine cells. The Japanese title has no terminal mark. The private Steam archive matches the Japanese skill and gives the spelling Lightspeed in slot 94.

The separate [Dill](dill-actions.md) case is Mikhail’s **Lightspeed!**, actor `154C`, speech origin `070E`, eleven cells. Its mark and timing are unchanged. The two presentations share the skill source.

The title uses the approved Bold face. Its 299 ink pixels span x143–198, leaving 41 blank pixels on both sides within x102–239. The native panel and lower name stay fixed. The new branch at `5E:EA24` reaches `5E:EA2D–35` after the existing bank, position and owner checks. It verifies the source, original length, panel width and full event. Code at `6D:AE00` copies two 288-byte rows from `6D:AF00`. The builder checks the existing callers, mirror, event allocations, long operands and archive entry.

The independent build on Verbena ends at `1d9c6c0329c87eee5a5f7091b1688213afff123dceb7ad4f64d63eb782cb5f8e`. Marigold includes this title with other work. The private speech experiment below was held back.

## Controller and clock checks

Two Snes9x cold runs use the same 54,350 frames of input. All game-state columns and eleven sampled CPU/register phases agree. The RAM digest differs on frames 53,114–53,479. Sampled differences stay within the checked drawing state, stack and title buffers. A source pointer sampled mid-transfer on 53,113 reads FD:2B70 in the control and FD:2B6C in the trial. Frames 53,116–53,149 are the only changed pictures, including on a second continuation with 9,000 extra idle frames. Verification compares every changed ink and outline pixel, and all pixels outside the title. The five other checkpoint tapes match exactly.

A separate Mesen fixture supplies the observed arguments to an existing draw caller. It checks one accepted and sixteen control requests. The matched draw takes ten extra master clocks and keeps its scanline. The largest rejected-case offset is 344 clocks on the same scanline. These are software-emulator observations.

## Separate diagnostic speech layer

The speech cart `080c2ac7043ede43cb89887203e4cb28375ccb5ed775d07472a66c8a06e3979f` adds these three calls for Robin only. The first part of the replay comes from the matching power-on run. The alternate controller tapes change button presses after frame 50,472. Each spoken move retains the original glyph shape for the mark with three clear pixels before it. The longer two preserve the right frame bits in the last tile.

| Steam name | Slot | FD source | Origin | Cell count | Mark x | Left and right | Casts |
|---|---:|---|---|---:|---:|---:|---:|
| Feint | 93 | 2B62 | 1312 | 7 | 185 | 36 px | 7 |
| Piercing Lightning | 98 | 2B94 | 130E | 11 | 212 | 23 px | 4 |
| Screwdriver | 100 | 2BA8 | 130D | 12 | 189 | 46 px | 2 |

The 13 casts each last 32 frames. All 416 changed pictures match the expected paper, lettering and mark with the rest of each picture intact. All 24 sampled CPU phases agree. The three altered tapes differ in 701, 1,590 and 1,581 RAM hashes respectively on the Robin return, Feint and Piercing Lightning tapes. Sampled bytes differ in the two speech rows and temporary stack. Party, random cursor and outcomes agree per tape. The other controller recordings match.

Mesen supplies draw arguments separately for 25 cases. All six existing translated calls retain their clocks. Three new requests shift by +12, −8 and +2 master clocks on the same scanline. Sixteen other requests exercise rejection, including alternative owners at the same event. Seven rejections shift a scanline. Wrong-bank probes stop at the original fallback before drawing from the artificial bank.

**Regression outside Yarmouth.** This diagnostic widens the mask at `5E:F906` from D411 to D401 and extends the late rejection path at `5E:DEA9`. The additional [Narcissus](narcissus.md) checks in `work/verbena-speed/earlier` reproduce three palace RAM-digest differences in the second, before and after tapes. The earliest triggers are FD:2B62 for actor 154C and FD:29C8 for actor 155B, both at B4A. Pictures remain identical. The title in isolation matches all three prior tapes. Keep the diagnostic separate for negative regression checks.

## Reproduce locally

Use new, empty directories for recordings. Existing proofs use the module defaults shown below.

```python
from tools import verbena_speed_review as g
base = g.v.verbena.read()
title = g.v.apply(base)
speech = g.w.apply(title)
# Fresh recordings only
# g.s.run.record(g.s.run.ROOT, base, title)
# g.w.record(g.w.FINAL, title, speech)
g.publish()
```

Run `PYTHONPATH=. python3 -B -m unittest tests.test_verbena_speed` for the independent checks. Combined title builds use `verbena_speed_check.verify(root, control, title, pins=pair, export=True)`. Pair the two frozen measurement digests in control, trial order.
