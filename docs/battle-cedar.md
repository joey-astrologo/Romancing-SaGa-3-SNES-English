# Katarina’s sword commands

[Dragon Scale Blade against Gwayne](../work/battle-cedar/e/6E6/menu.png) · [Doppelslasher against the Abyssal Naga](../work/battle-cedar/e/A16/menu.png) · [Assisted solo setup](post-combat.md)

The [Cedar command change](../tools/battle_cedar.py) uses both full Steam names in the approved Bold font. The item archive and Unity records agree on Dragon Scale Blade. The SFC skill name matches the Japanese Steam record for Doppelslasher. These tests equip the blade and teach Katarina the skill before the fight. Both bosses start with their normal HP.

| SFC record | Steam name | Ink and outline width | White pixels | Outline pixels |
| --- | --- | ---: | ---: | ---: |
| Item 17, FD:0308, 竜鱗の剣 | Dragon Scale Blade | 103 | 505 | 461 |
| Skill 27, FD:28CE, 分身剣 | Doppelslasher | 74 | 380 | 349 |

## Panel size and timing

The [width hook](../asm/battle_cedar.asm) at C2:384B recognizes the eight-byte weapon record in the first row. It preserves the original count of four glyphs in scratch memory and requests seven cells for the panel. The visible right edge moves 40 pixels, leaving 104 aligned pixels for each name. Dragon Scale Blade has one pixel to spare. The frame, cursor, costs and WP still use the game’s own drawing routines.

The draw hook at C2:380F requires a seven-cell panel and the exact bank, source and position of the weapon or first technique. It stages the last three Japanese weapon glyphs before covering them with the English tiles. It writes the skill row directly. Both include the left frame edge and checkerboard. Other widths and skill positions keep the existing renderer. The code and tile data lie within EA:0EE0–0F7F and D9:FAA2–FEBF.

The first direct replacement finished one frame early. Drawing the entire Japanese blade before copying the translation shifted a temporary selection one frame late on the three later turns of each fight. The revised measurement and staging preserve both complete standalone traces from Grove, including the temporary selection, action order, HP, WP, victory and reply timing.

| Fight | Action and HP records | Final WP | Pause | Close |
| --- | ---: | ---: | ---: | ---: |
| [Gwayne](../work/battle-cedar/e/6E6/trace.tsv) | 58 | 75 | 11541 | 11682 |
| [Abyssal Naga](../work/battle-cedar/e/A16/trace.tsv) | 68 | 63 | 12727 | 12778 |

## Announcement remains in Japanese

A [separate trial](../work/battle-cedar/b/6E6/speech1.png) fit the full skill name and exclamation mark into a wider speech bubble. The next action moved from frame 8438 to 8439 for Gwayne and from 9528 to 9529 for the Naga. Later damage changed. Cedar keeps the original speech path. The verifier checks the original announcement timing on all seven calls, plus the first input buffer, output buffer and screenshot of each encounter.

## Rechecking

Run `python3 -B -m unittest discover -s tests -p test_battle_cedar.py` to check the Steam matches, cartridge guards, tile data and unchanged speech hooks. The paired Mesen captures use the same [boss fixture](../tests/mesen/cedar-boss.lua) on Grove and Cedar. The verifier compares each row’s exact ink and outline with the Bold glyphs, then checks the frame and every pixel outside the enlarged list.

```python
from pathlib import Path
from tools import battle_cedar, cedar_build, grove_build, post_combat

root = Path("work/cedar-boss-recheck").resolve()
parent = grove_build.build()
trial = cedar_build.build(parent)
for side, build in (("control", parent), ("trial", trial)):
    folder = root / side
    folder.mkdir(parents=True)
    post_combat.capture(folder, build, ("menus",), cedar=True)
    for key in post_combat.SCENES:
        post_combat.verify_case(folder / ("menus" + key), key, "menus", build)
for key in post_combat.SCENES:
    print(battle_cedar.verify(root / "control", root / "trial", key))
```
