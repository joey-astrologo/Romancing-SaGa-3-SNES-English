# Battle attack items

[Side-by-side Mesen captures](../work/item-attack/index.html) · [Earlier potion checks](item-wide-potions.md)

The private [builder](../tools/item_attack.py) accepts `f1e1457c` and produces `f90ff437`. The three additional names match both local Steam sources and the SFC records. With the prior two potion trials, all eight item slots 00–07 now have English labels in the tested command and action panels.

| SFC pointer | Steam item | Japanese | English | Advance | Available width |
| --- | --- | --- | --- | --- | --- |
| FD:02A8 | 6 | 精霊石 | Faerie Stone | 68 px | 80 px |
| FD:02B0 | 7 | 火星の砂 | Celestial Dust | 76 px | 80 px |
| FD:02B8 | 8 | 永久氷晶 | Everfrost Crystal | 95 px | 104 px |

The [assembly](../asm/item_attack.asm) adjusts the measured width at `C2:384B` and `C2:CC41` for those eight-byte FD records. The first two names request five cells. Everfrost Crystal needs seven because the stock six-cell layout only allows 88 pixels. The lettering uses 96 pixels of tile storage with another 8 pixels of native checkerboard inside the right border. The upper-right Crystal panel follows the native seven-cell alignment, which places its right edge 8 pixels farther left than the five-cell panel. All English foreground and outline pixels fit. No source names or attacks were edited.

The code chains the previous hooks at `C2:3813` and `C2:CC78` and intercepts the original command draw at `C2:380F`. The checked extension area is `5D:4000–46FF`. The last graphics byte is at `5D:465F`. Both cartridge checksum copies are updated.

## Timing and use

The first wide trial changed the order of combat actions for Faerie Stone and the second Crystal. The wider panel left less time for the original Japanese lettering beneath the replacement. The final version draws one complete Japanese glyph under Faerie Stone on both paths and under the Crystal command, then restores the original record length and count. The Crystal command has a short alignment loop. The completed English tiles still reach VRAM on the original frames. Two internal steps move by a frame. The first Crystal command reaches the intermediate `C2:3813` call at 8291 instead of 8292. Celestial Dust reaches two actor name calls at 9283 instead of 9282.

The [fixture](../tests/mesen/item_attack.lua) prepares two equipped doses and redirects the encounter to Gwayne, then leaves combat updates to the game. It records the actor command and target bytes at `7E:1545`, `1542` and `1543`, the five enemy HP words starting at `7E:2014`, Katarina’s HP, slot consumption and RNG. In these runs only Gwayne has enemy HP. The measured losses apply to this encounter.

| Item | Input and use | Damage | Enemy HP |
| --- | --- | --- | --- |
| Faerie Stone | A starts the attack directly. B falls during combat. One item is consumed. | 264 | 16000 → 15736 |
| Celestial Dust | B cancels targeting, then A reselects and confirms. Both equipped items are used. | 397, 397 | 16000 → 15603 → 15206 |
| Everfrost Crystal | B cancels targeting, then A reselects and confirms. Both equipped items are used. | 284, 280 | 16000 → 15716 → 15436 |

Each pair agrees on all 2,049 sampled frames and 68 retained actor records. Twelve command and action draws have 144 full VRAM comparisons, including the new side rail and the exact additional top and bottom tiles. Each tested label matches all Bold foreground and outline pixels. A continuing spell animation can differ across screenshot readbacks during the second command at offset 1230. That check compares lettering and the full VRAM snapshots instead of the surrounding animation.

This single-enemy setup does not establish which items can target groups, nor does it test inventory write-back after the battle.

## Returning to commands

Five additional runs preserve the recorded HP, inventory and combat timelines for all previous potions. After the final Balm, Panacea and Supreme Balm, the internal Punch draw returns one frame later. The [return probe](../tests/mesen/item_attack_punch.lua) records each affected case on both cartridges at the original frame numbers. It checks both Punch tile strips against the original Bold renderer and compares all 65,536 video RAM bytes for 18 consecutive frames per pair. The Balm and Panacea strips appear on frame 9928 and the Supreme Balm strips on frame 10018.

## Reproduction

Run `python3 -B -m tools.item_attack` to rebuild the gallery and verify the existing evidence. The tests are in `tests.test_item_attack`. Fresh capture requires the saved [wide potion](item-wide-potions.md) reference, the local Inventory trial and Mesen. Seventeen cold boots run at most two at a time.

```python
from tools import item_attack as a

root = a.ROOT / "fresh"
a.replay(root, a.parent())
a.gallery(root, a.verify(root))
```
