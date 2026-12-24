# Skills menu categories

The first nine rows use the remaster system labels without the repeated word “Skill”. The tenth is the blue **Forget** command, 封印する in Japanese. The SFC puts Shortsword ahead of Spear, reversing their order in the remaster data. All ten labels use the same Bold font as the equipped techniques.

| SFC row | Remaster system ID | Label | Width in pixels |
| --- | --- | --- | --- |
| 1 | 575 | Sword | 33 |
| 2 | 576 | Greatsword | 62 |
| 3 | 577 | Axe | 21 |
| 4 | 578 | Club | 24 |
| 5 | 580 | Shortsword | 61 |
| 6 | 579 | Spear | 31 |
| 7 | 581 | Bow | 23 |
| 8 | 582 | Martial | 38 |
| 9 | 583 | Ward | 27 |
| 10 | 584 | Forget | 36 |

## Layout and scope

The original BG2 maps at C5:4360 and C5:43A8 reference glyphs in the shared FD:F8FF menu font. The patch redirects only the map pointers at C5:440C, C5:4411, C5:441D and C5:4422 to D7:FE00–FE55. Native drawing routines still apply both colors and place each category at x=320. Four 16-pixel cells fit before the next field at x=384.

In the Field preview, C5:3411 checks the menu mode before loading the second glyph list. Mode zero branches through C5:29E0 to C5:F9D4. Character creation keeps its original reader. The standalone category experiment uses a separate check at C5:3440. The supplementary DMA sends 27 cells from D7:F600–FCBF to VRAM bytes $6800–6EBF. The next native DMA sets a fresh source, length and destination. The mode guard skips the new transfer on the observed mode 5 character setup. Earlier field scenes can leave graphics at these addresses. The paired replay checks their replacement leaves the party and character screens visually intact. A route that rewrites these tiles after opening the party menu would need a separate check.

## Replay evidence

Two Mesen instances boot with the same input and isolated SRAM. The control and trial differ only by the category edits and checksum. Seventeen screenshot pairs cover the party screen, character selection, all ten cursor rows, the Parry description, cancellation, selecting and forgetting Artful Slash and returning to the party. No RAM writes or injected techniques enter this replay. The game changes Khalid's first four technique slots at $F237 from 0F 11 6E FF to 0F 6E FF FF only after the confirmed action. Cancel keeps all four bytes intact.

Each sample compares every byte of VRAM from $6800 through $BFFF against the expected tile and map edits. The map remains in memory after returning to the party. Visible labels must match the Bold masks exactly. The verifier checks the hand position on every row, the same menu call frames and unchanged pixels around the labels. An extra DMA can shift the animation timing, so the verifier accepts reviewed portrait and flashing cursor poses in their specific regions. This covers Khalid in the opening party. Learning techniques, longer lists and other party compositions remain untested here.

The combined Field trial ending in 02530c passed against its matching control ending in 2a9802. The local gallery is [tech-categories.html](../work/tech-categories.html).

Run the unit tests with `python3 -B -m unittest discover -s tests -p test_tech_categories.py`. To reproduce the standalone check in a new folder, use the following from the repository root.

```python
from pathlib import Path
from tools import roster, tech_categories

base = roster.build()[1]
image = tech_categories.apply(base)
root = Path("work/categories-replay")
tech_categories.replay(root, base, image)
print(tech_categories.verify(root, base, image))
tech_categories.gallery(root, Path("work/tech-categories.html"))
```
