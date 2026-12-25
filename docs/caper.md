# Caper battle commands

[Side-by-side comparisons](../work/caper/verified/index.html) · [Fifth-row measurements](../work/caper/shortcut/results.json) · [Combined measurements](../work/caper/verified/results.json) · [Caraway parent](caraway-commands.md)

Both private experiments start with the Caraway image. Only the standalone fifth-row correction has passed the three full recorded walks. Neither image replaces Chervil or the standard Juniper Events ROM and IPS. They inherit two provisional layouts from Sorrel.

## Independent fifth-row fix

The existing Defend and Flee handlers checked the command index against four. The change at file offset `5E69A7` increases this upper bound to five. The fifth pair of tile strips starts at `7E:9A30` and `7E:9C30`, inside the five-row working area. The only other changed bytes are the two copies of the checksum and its complement.

The test image has SHA-256 `109e5c368a08a62c2455299c220e4b874c36ef84b94b49c76380fa18d9ea6f20`. Every byte of the three field logs, including full work RAM digests, and all 58 screenshots matches the Caraway power-on evidence. These runs use Thomas, Sarah and Ellen and cover 541,143 frames per image. Two additional checkpoint recordings actually invoke the fifth-row shortcut. Defend on Khalid and Flee on Julian use the expected Bold pixels and outline. Nothing changes outside the label. Pressing B restores the original screenshot byte for byte in both cases.

## Combined trial

The experimental image has SHA-256 `8fb3abf3354fb7fd71ab8ccebb16f229233ed0a57e8881bde2ab05151c803e5d`. It also contains the fifth-row correction. The full Steam spellings and the Japanese records are checked against the local database before insertion.

| Name | New positions, counted from the top |
| --- | --- |
| Brusque Slice | Third on Julian’s short and long lists |
| Artful Slash | Fourth after Brusque Slice |
| Demilune | Fifth after Knee Split |
| Shadow Weave | Second on the short list, second or third on the five-cell list |
| Rapid Volley | Second or third on the five-cell list, third on the seven-cell list |
| Id Break | Fourth after Rapid Volley |

The original four-cell windows have 64 pixels. Brusque Slice needs 73 and Shadow Weave needs 77. Measuring at least five cells provides 80 pixels with the existing font, cursor, cost and left margin. Only those two short lists skip an additional temporary glyph. The isolated draw finishes one frame earlier in their synthetic Mesen fixtures. The later full-row transfers still have to fit within the panel animation.

The tests cover 32 Mesen draws, six width probes and 29 Snes9x screenshot pairs. The three 25,070-frame opening segments, a 9,000-frame checkpoint at the pass and eight button sequences match the recorded gameplay fields. The measured labels, shortcuts and restores are checked separately. A checkpoint at the pass confirms a local layout only.

### Keep the combined image out of playtesting

Longer 65,000-frame runs with the same controller inputs show mismatches. The table gives the first differing frame in each group.

| Route | Party digest | Timer | Event, position or random cursor |
| --- | ---: | ---: | ---: |
| Ellen | 29,323 | 29,438 | 29,440 |
| Thomas | 42,073 | 42,073 | 42,094 |
| Sarah | 43,175 | 43,175 | 43,196 |

At the first different party sample on Ellen’s route, the sole change is the location byte at `F30E` (51 versus 5B in hexadecimal). The following sample agrees. The timer begins to differ 115 frames later. The first differing party sample for Thomas and Sarah changes only `F30D`, the frame counter within the play timer. Twelve work RAM samples per route and image match their original recording digests. The comparison includes pictures taken 351 frames after each first difference. These runs also change later field and random state. The controller comparisons remain unresolved. Check Ellen’s event 855 transition first, then the approach to the next encounter on the other routes. Compare the ordinary and widened panels separately. Keep the existing failure recording when testing the next revision.

## Verification

Use `python3 -B -m tools.caper_check` to regenerate the comparison from private recordings. Run `python3 -B -m unittest tests.test_caper_commands tests.test_caraway_commands tests.test_cumin_walk tests.test_cumin_progress` for the related regression checks. The test for the combined trial verifies that the recorded mismatches keep it on hold.

The independent producer is `tools.caper_fifth.record`. The Caraway checkpoints come from `tools.caper_replay.survey`. The combined producers are `tools.caper_replay.record`, `tools.caper_replay.extended`, `tools.caper_replay.transitions` and `tools.caper_clock.record`. Use empty output directories for new recordings. The original inputs and the survey checkpoints stay private.
