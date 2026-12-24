# Quality Balm and Supreme Balm

[Private Mesen comparison](../work/item-wide-potions/index.html) · [Earlier potion trial](item-potions.md)

The [builder](../tools/item_wide_potions.py) accepts the private `141d5635` cartridge and produces `f1e1457c`. It touches four existing long calls, the checked mirror at `5D:0800–0BBF` and the two header checksums. Original item records and the width table remain intact.

| Original pointer | Steam item | Japanese | English | Bold advance |
| --- | --- | --- | --- | --- |
| FD:0288 | 2 | 高級傷薬 | Quality Balm | 67 px |
| FD:0290 | 3 | 最高傷薬 | Supreme Balm | 74 px |

These exact names need more than four 16-pixel cells. The [assembly](../asm/item_wide_potions.asm) runs the original width call and returns five cells only for the two matching eight-byte FD records with an original result of four. At `C2:384B` the override is limited to command row zero. At `C2:CC41` the action receives the same measurement. The native code uses it to draw the wider frame and calculate its anchor, including the right-aligned player action. The earlier Birch action approach needed a separate late alignment check. Here the new width is available before the frame is built, so the existing anchor code remains untouched.

The hooks at `C2:3813` and `C2:CC78` chain the previous potion code. They copy only the matching name at the expected staging position and five-cell width. The trial retains the original left rail, checkerboard and the native right rail. The command stays at x 32 and the action begins at x 168 instead of x 184. Both use 80 pixels. Source and outline checks reject clipped lettering.

## Observations

The [fixture](../tests/mesen/item_wide_potions.lua) uses the same assisted Gwayne encounter as [item use](item-help-use.md). It fills two equipped slots with the selected potion before combat. The game handles all combat HP, item consumption and targeting. A opens targeting, B returns to the item, and two A presses select and confirm. The first dose is consumed at frame 8852 after damage reduces HP from 999 to 693. Both items reach 999 HP at 8896. This only demonstrates recovery to the cap. On these input schedules, the second Quality Balm remains equipped while the second Supreme Balm is consumed at 9472.

* Both pairs match across 2,049 logged samples and 68 complete actor snapshots per test. All 77 Quality Balm and 99 Supreme Balm text call observations retain the control frames. Cycle counts can differ.
* Eight visible commands and actions reproduce all 359 or 364 Bold foreground pixels, their outlines and the surrounding screen. Across 96 full video RAM snapshots, changes are confined to the expected lettering, moved side rail and two new top and bottom border tiles. Command transfers still occur at 8297, 8471 and, for Supreme Balm, 9285. Action transfers occur at 8857 and, for Supreme Balm, 9477.
* Three additional replays on the new cartridge preserve the earlier Balm, Panacea and Depetrifier results, including 38 video RAM comparisons for Balm. The coverage is Katarina in this encounter. It does not cover every formation, item effect or post-victory write-back.

Run `python3 -B -m tools.item_wide_potions` to verify the recordings and rebuild the comparison. Run `python3 -B -m unittest tests.test_item_wide_potions` for source, assembly, guard and optional replay checks. For a fresh set, keep the earlier potion trial recordings as references and use the following in a Python session.

```python
from tools import item_wide_potions as w

root = w.ROOT / "fresh"
w.replay(root, w.parent())
w.gallery(root, w.verify(root))
```
