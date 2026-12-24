# Defense and level figures in Equipment and Inventory

[Paired screenshots](../work/yew-defense/index.html) · [Builder and checks](../tools/yew_defense.py) · [Saved-byte guard](../asm/yew_defense.asm) · [Additional Mesen fixtures](../tests/mesen/yew_defense.lua)

This private trial takes [Yew Equipment](yew-equipment.md) `0925d3ac` to `8ff3c99d`. It applies the approved 10-pixel spacing to physical and magic defense and the level numbers to the right of the icons. Both Equipment and Inventory use this recipient panel. It leaves item names, the actual gear list and the Skills selector intact. No new glyphs or transfers are needed.

## Sources and layout

| Figures | Native data | Local call | Position on a 512-pixel capture |
| --- | --- | --- | --- |
| Physical and magic defense | 7E:3D42 and 3D43 | 5D:F8A7 and F8BD | x336 and 448, y62 |
| Five weapon levels | Actor offsets 25–29 hex | 5D:F756 | x464, y190–318 |
| Up to two magic levels | First two nonzero values at actor offsets 2A–2F hex | 5D:F7EF | x464, y350 and 382 |

The [same shared masks](ash-digits.md) place the eight-pixel numeral shapes at offsets 8 and 18 in each 32-pixel pair. Single digits retain a blank tens column. The original code clears both optional rows before redrawing the active icons. The new calls still run the game’s original decimal conversion. Each visible digit receives the corresponding compact tile reference.

The unchanged routine at C5:6714 sums physical and magic defense from the four armor slots. It reads bytes 0 and 2 of nine-byte records starting at FE:0180, indexed by item ID minus 60 hex. It caps both sums at 99. The verifier independently computes these sums on the ordinary records. The level calls instead read the actor bytes directly. A fifteen-byte routine at 5D:FB80–FB8E sends any value above 99 to the old formatter. The fixture deliberately supplies 100 and 255 to confirm identical legacy tile references. No modification to saved data or the game's handling of such records is intended.

## Emulator evidence

The first two paired runs use unassisted inputs and ordinary game values. The four established control recordings share the complete `0925d3ac` digest. The limit, switch and group cases use fresh control and trial boots.

| Route | State records | Full VRAM comparisons | Coverage |
| --- | ---: | ---: | --- |
| Julian | 715 | 127 | All six normal party members and wraparound. Thomas has one magic level |
| Katarina | 1,621 | 66 | Remove the Silk Shirt, confirm lower defenses, open the unchanged Skills selector |
| Equipment to Inventory | 2,821 | 106 | Prepared Skill Salts, cancel and retry, return to the field |
| Assisted party | 1,021 | 142 | Six members with temporary color and attribute inputs |
| Display limits | 1,021 | 142 | Defense 0–99, two-digit weapon levels, two magic rows, blank rows and oversized bytes |
| Inventory switch | 2,641 | 3 | Choose the second recipient and apply Skill Salts |
| Group recovery | 2,641 | 3 | Barrier Stone on two members |

The limit fixture uses prepared level bytes and replaces the displayed defense counters after armor calculation. These values test display bounds. The Julian and Katarina runs exercise the calculation itself. The switch and group cases each check 603 consecutive frames of defense and level references plus the seven primary attributes. The group test also compares 192 point maps and every sampled graphics transfer.

Across the seven pairs, all 12,481 sampled states matched. The expected VRAM images change only the intended digit references. All 15,106 writes to display brightness agree on frame, scanline and value. The checks do not require the exact horizontal clock within each line. One internal CPU observation differs on the switch route. On frame 9395 the input loop at C5:7891 reaches scanline 36 in the trial and 37 in the control. Both unblank at line 258 of the preceding vertical blank. The verifier pins that single observation explicitly. All button frames, party contents, bag quantities, recovery updates and recorded outcomes agree.

The 33 screenshot comparisons exclude moving portraits. During group healing they also exclude animated point counters, checked independently in video memory. The emulator tests cover these inputs and fixtures only. Physical hardware and all possible gear combinations remain untested.

## Recheck

Run `python3 -B -m unittest tests.test_yew_defense tests.test_yew_equipment tests.test_yew_digits tests.test_ash_digits` from the project root. For an independent set of paired recordings choose an empty directory. The driver runs at most two Mesen processes. To recheck the recorded run, omit replay and use `root = defense.ROOT`.

```python
from tools import yew_defense as defense

base = defense.original()
image = defense.apply(base)
root = defense.ROOT / "repeat"
defense.replay(root, base, image)
print(defense.verify(root, base, image))
print(defense.gallery(root))
```
