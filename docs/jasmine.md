# Jasmine · Mikhail’s other battle commands

[Compare the two openings](../work/jasmine/final/index.html) · [Measurements](../work/jasmine/final/results.json)

**Private experiment.** Mikhail has a second set of commands in the throne battle. Pressing Right twice from Estoc reaches his staff. Three more presses reach his sun magic. The same rows appear when he acts third on Katarina’s route (155B) or second on Khalid’s (154C). Both are normal controller paths. No inventory, party or skill data was changed.

| Steam label | Japanese | Slot | Pointer | Row | Width in cells |
| --- | --- | --- | --- | --- | --- |
| Staff of Vivacity | 生命の杖 | Item 46 | FD:03F0 | 1 | 9 |
| Crushing Blow | ハードヒット | Skill 74 | FD:2AA4 | 2 | 9 |
| Power Heal | パワーヒール | Skill 85 | FD:2B12 | 3 | 9 |
| Staff Strike | シャッタースタッフ | Skill 92 | FD:2B58 | 4 | 9 |
| Sunshine | サンシャイン | Skill 198 | FD:2F7C | 1 | 6 |

The local slots database verifies the Japanese match, English title, record type, length and source bytes. These five records account for ten command placements. They do not add field dialogue or change attack announcements.

## Layout and control

The screens retain the existing Bold face, cursor, prices in WP or MP, panel widths and left alignment. Staff of Vivacity has five blank columns between each pair of words. A first 192-byte half-row included the 16-byte left rail, leaving 88 pixels for the name. This clipped two columns of the final y. A 208-byte transfer gives 96 usable pixels for the original glyphs and outline. No letter or word spacing changed.

The ordinary reader extends Peony’s 15 entries with a two-byte lookup. Existing offsets remain positive. New entries set bit 15 and dispatch to a second reader. The original event, bank, pointer, owner, origin, width and record length checks still apply. The staff skips a two-byte first glyph while staging. The four skills skip one byte. The eight earlier Mesen samples return at the original clocks.

The first working command image exposed another issue. Pressing L to show Defend and then B used a separate redraw, leaving the highlighted line in Japanese. The second reader checks the same conditions on that path. It preserves the earlier Caraway matches and rejoins FE:AADA for other titles. Unknown shortcut cancellations outside these two openings may take additional time. The main Fennel hook and the original fallback remain available as the separate initial trial.

## Cartridge and safeguards

| Purpose | SHA-256 |
| --- | --- |
| Iris pilot | `dfbed6e4fcf10cf4643ee9600195522f1c7ba2ffd87bf4e9ca47313f5452011a` |
| Command list only | `f27ae2d49ba4774c54b31b5519ae8158643715807574cdac932eeb75539907fe` |
| List plus restored commands | `653e5f2f17d5e1266b32506dd2028e8e268e07faf548048acaac268148e62da7` |

The new lookup is at 68:7000–71FF, the cancel reader at 68:7200–72BD, the two command readers and records in 68:7300–75FF, and masks within 68:7600–7B3F and 68:7C00–7FBF. Three potential long references at 68:72FF, 7B52 and 7FFC remain clear. A jump at 68:85FD–85FF and the replacement at 68:8614–8629 keep the original entry and continuation. The cancel branch uses 6A:915A–915D. All new ranges are checked against the stock mirror, existing long references and event extents. Source, reader and lookup hashes are pinned.

## Observations

* Both Snes9x cold openings, through frames 30,977 and 76,480, have identical recorded state, video and CPU evidence to the Iris pilot, including the 19,586 prior battle frames.
* Fourteen paired replays resume from the same checkpoints. Each route cycles through all the entries, restores all five after Defend, then tests each of the five commands in separate runs. Every run follows with 48 A taps. Across 37,581 frames, all 3,593 changed pictures are confined to the menus. The verifier checks each visible eight-pixel strip as the panel moves and during partial redraws. The paired images agree on controller input, party, actor, event, cursor and bank 7F. In two samples a native FE draw pointer differed by four bytes with identical pictures. The full logs, screenshots, RAM digests and video files are pinned.
* Thirty Mesen pairs use the controlled Peony draw checkpoint. The ten replacements retain the incoming X and Y results, stack and return frame and scanline. As in Peony the temporary accumulator differs, with the postprocessor returning zero in the active eight bits. The final return is within 58 master clocks of control. Eight earlier commands retain exact timings and pixels. Twelve rejection cases retain their previous output, with up to 1,216 extra master clocks and a one-scanline change. These forced inputs cover other owners, banks, widths, events, positions and record lengths.
* The checks cover Mikhail’s visible commands and the B redraw on both recorded party orders. They do not certify every other battle, action title, menu width or console behavior.

## Repeat locally

Use `tools.jasmine_cancel.apply(tools.iris_pilot.read())` for the corrected image. The complete edit list is `tools.jasmine_cancel.combined(parent)`. The initial study remains available via `tools.jasmine.apply(parent)`. For a fresh directory with the existing Iris pilot controls and paired Mesen baselines, run the following commands in Python.

```python
from pathlib import Path
from tools import jasmine_cancel as q, jasmine_run as run, jasmine_draw as draw, jasmine_check as c

root = Path("work/jasmine/recheck").resolve()
parent = q.j.pilot.read()
image = q.apply(parent)
run.replay(root, parent, image)
for tag in ("draws", "guards"):
    draw.capture(root/tag, image, negative=tag=="guards")
c.publish_review(root)
```

Verify the retained report with `tools.jasmine_check.verify()` or run `PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_jasmine.py'`.
