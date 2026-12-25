# Julian’s two forest action titles

[Paired battle pictures](../work/sage-actions/index.html) · [Measurements](../work/sage-actions/results.json) · [Builder and replay](../tools/sage_actions.py) · [Reader](../asm/sage_actions.asm)

The ordinary Julian controller route exposes two Japanese party actions in the [aligned Thyme comparison](thyme-aligned.md). This independent trial changes the upper-right panel for both. All 25,300 gameplay samples agree, and only those two titles differ across 25,301 pictures.

| Frames | SFC text | Steam skill and slot | Source | Actor | Interior | Left / right |
| --- | --- | --- | --- | --- | --- | --- |
| 21,086–21,119 | 失礼剣 | Brusque Slice · 18 | FD:2874 | 153D | 80 px | 3 / 8 px |
| 23,170–23,203 | スカルクラッシュ | Headsplitter · 57 | FD:29FA | 155B | 120 px | 29 / 29 px |

The action records match the local Japanese SFC bytes and both Steam language entries. Brusque Slice reuses the same Bold lettering as the existing 155B placement. Its original three cells grow to five while retaining the right edge. The five-pixel margin difference stays below the ten-pixel threshold. Headsplitter keeps the original eight-cell window. Its last half-cell contains the right border, so the text is centered in the remaining 120 pixels. Neither action has a spoken exclamation mark.

## Trial scope

The parent SHA-256 is `e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610`. The trial is `7ed82050e455663b94cee5282ed3757fdd2134cc922853f73b3cab3b4a3d1a65`.

- Branch operands at 5E:DB25, DB36 and DBA7 use previously untouched mirror bytes at DB73–DB78 and DBC9–DBCB. The new reader, two transfers and Headsplitter graphics occupy portions of 5E:EA00–EDFF. The builder checks the input reader, exact tile bytes, mirror identity, prior references and output hash.
- Thyme’s bank and origin checks run first. The added tests check the exact actor, source and cell count. Rejected cases return to Thyme’s fallback. The earlier low-item dispatcher and its timing are untouched.
- The scope is the two observed actor placements. Other actors and other battle interfaces may still show Japanese.

## Evidence

**Julian.** Both Snes9x runs use the same 28,600 controller ticks from reset. The ordinary state stream, dialogue, party, items and RNG match exactly. The 4,026 detailed memory and video samples cover the activation of both panels and the end of each drawing operation. All 68 changed images are confined to the two title rectangles. The tests check both lettering masks with their dark outlines and pin all picture hashes, including the forest lighting.

The 766 temporary full-memory differences are confined to the drawing buffers, renderer scratch, return stack and the 32-pixel horizontal adjustment for Brusque Slice. A single intermediate action pointer at frame 23,167 reads FD:29FF in the native draw and FD:29FA in the new one. CPU snapshots differ only during the two active Headsplitter samples at frames 23,166 and 23,167. They agree again by frame 23,168, before the title appears.

**Existing routes.** Fresh Thomas and Khalid recordings reproduce the corresponding aligned Thyme field, turn, screen and memory records byte for byte, including the 7,620 detailed samples around the five earlier actions and Khalid’s palace combat. The replay uses the same kitchen controls as Thyme.

**Assisted controls.** The [Mesen test](../tests/mesen/sage_actions.lua) sets the observed source and actor only for display and right alignment in Defend. The first two titles and the 2,800 combat records per case agree. Both new draws finish on the same frame and scanline as the controls. The table gives trial minus control in master clocks.

| Third panel | After drawing | After alignment |
| --- | ---: | ---: |
| Brusque Slice at 153D | −12 | +200 |
| Headsplitter at 155B | −16 | −16 |
| Earlier Brusque Slice at 155B | 0 | 0 |
| Rejected Brusque Slice at 154C | +94 | +188 |
| Rejected Headsplitter at 153D | +146 | +186 |

The two rejected actors retain Japanese graphics. The Headsplitter fallback changes one temporary byte at 09FA, pinned at both return points. The five cases check the complete transferred window, register traces and resulting pictures.

## Recheck

```python
from tools import sage_actions as s
control = s.parent()
trial = s.apply(control)
print(s.verify(s.ROOT, control, trial, prior=True))
```

For a new output directory, use `s.replay(root, control, trial, prior=True)` and `s.verify(root, control, trial, write=True, prior=True)`. The optional prior comparison expects the original Thomas and Khalid controls. Leave it disabled for a combined build whose story inputs differ. Run the focused checks with `python3 -B -m unittest discover -s tests -p test_sage_actions.py`.

## Combined Sage

[Combined screenshots](../work/sage/aligned/combat/index.html) · [Combined measurements](../work/sage/aligned/combat/results.json)

The control `16bf9e92f07a0bf6cb73972fafc0fac7ba27243e5185e59eecf727f4881bfec1` includes the bedroom and inn timing corrections and Warehouse changes. The candidate `ab79bde180049ab0ec4b70f2520f5a80ca83e8a42b8c61bfcc824d38cf5af3e1` adds only the two verified action positions and the resulting checksum. Each Julian cartridge was replayed from reset. Both sides reproduce the standalone recordings exactly, including the 68 title frames and their surrounding forest animation. The independent campaign capture on the same cartridge agrees on the state stream, dialogue log and all recorded story events.

The first [screenshots](../work/sage/combined/combat/index.html) and [measurements](../work/sage/combined/combat/results.json) preserve the comparison of `382244a6` and `e79bd619`. That trial passed the battle checks but required a separate dialogue timing correction on Sarah's route. The [second trial](../work/sage/timed/combat/index.html) and its [measurements](../work/sage/timed/combat/results.json) compare `940f0600` against `b4da37d7` before the inn timing correction. The regression tests recheck the three pairs independently.

The combined verifier also requires the complete Thomas and Khalid route recordings against aligned Thyme. It checks every field and turn record, the compressed video and WRAM, the earlier action checkpoints, Thomas’s inventory snapshots and Khalid’s palace trace. Use the following call to verify the saved evidence without launching an emulator.

```python
from tools import sage as s
print(s.battle.verify(s.FINAL / "combat", s.read("no_battle"), s.read(), prior=True))
```
