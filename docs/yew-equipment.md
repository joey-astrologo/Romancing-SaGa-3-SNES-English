# Equipment recipient attributes

[Side-by-side Mesen captures](../work/yew-equipment/index.html) · [Builder and verifier](../tools/yew_equipment.py) · [Local assembly](../asm/yew_equipment.asm) · [Replay driver](../tests/mesen/yew_equipment.lua)

The private Yew candidate `0925d3ac` changes seven attributes on the party screen shown when choosing Equipment. Its control is Yew `f98767d2`. Both use the same ten-pixel treatment for [Inventory recipients](yew-digits.md).

Strength, Dex, Agility, Stamina, Magic, Will and Charm use the original numeral shapes. Each eight-pixel mask fits inside its ten-pixel column. The masks start at x344 and x354 on a 512-pixel capture. The tens column stays blank for single digits. The ordinary Julian scene and the assisted red 99 in the gallery show the same cells at both spacings. Defense, weapon levels, the left-hand party list and the weapon and armor lists keep their previous rendering.

## Why the selector has its own guard

The Equipment and Skills recipient screens call the same code. Only the five-byte sequences at C5:3C04 and C5:3C74 change in the original game banks. The wrapper occupies 5D:FB00–FB79. The builder verifies the mirror, the two call sites and the complete input and output digests.

The wrapper stores the slot in the original direct-page byte 06. It requires field command D6 to be zero, a party count of 1–6 and every member’s title below 28. Otherwise it returns through the corresponding original call at C5:2E45 or C5:2E70. Supported Equipment entries and switches call Yew’s existing 5D:F95A drawer without changing the shared reader, masks or Inventory dispatch. This keeps the effective stat calculation and palette selection. The old overlay first drew the Japanese panel. The new path draws English directly and keeps the original two additional waits on entry, after the render. Placing them before drawing caused a two-frame intermediate discrepancy at 7E:0914 and was rejected.

## Results

| Route | Matched state samples | Paired VRAM and party snapshots | What was exercised |
| --- | ---: | ---: | --- |
| Katarina | 1,621 | 66 | Equipment, item names, Armor, Remove, return, then open the Skills selector |
| Equipment to Inventory | 2,821 | 106 | Cancel and retry a Skill Salts use, return to the field |
| Assisted party | 1,021 | 142 | Six switches including wraparound, three colors, one- and two-digit numbers |
| Julian | 715 | 127 | Controller-only opening and battle, then all six ordinary party members and wraparound |

All 6,178 state samples and 441 party records matched. The 1,280-byte records include the bag, character data, equipment and flags. The normal route moves the Silk Shirt from actor offset 4B to the bag at 32E and shows both defenses dropping from three to zero. The Inventory route prepares the bag and starts WP at one. Skill Salts raises WP to 26 and leaves one item from a stack of two. The complete contents of video memory match again once the Inventory target opens, including on cancellation, retry and the return to the field.

The assisted party adds five copies of Katarina’s record and assigns test identifiers. A test callback sets the computed display value and color before the two-digit formatter, covering 0, 8, 9, 10, 11, 20, 22, 28, 33, 40, 50, 65, 77, 88 and 99. These are display boundaries, independent of achievable progression. The Julian replay writes no test values. It uses the established input holds at 5850 and 8430.

The checks inspect the complete video memory snapshots. On entry the compact masks arrive at input +5, the attribute references at +6 and all English labels at +7. The control's English overlay settles at +9. In Julian’s party, the dynamic title and points graphics change at +3 of each switch. The assisted clones share those graphics. On both routes the seven attribute rows change at +4, matching the controls. The first 17 frames of each switch are sampled individually. The new entry no longer extends forced blank to scanline 11 on these routes. The existing Skills entry and field transition still have their own late writes. No new late screen-blank interval appeared.

The selector repacks the existing labels and temporarily uses VRAM byte range 2C00–30BF. Its last three cells at 3000–30BF persist in hidden memory after leaving the selector until a later upload. The verifier checks their exact bytes and requires the rest of the tile data to be restored. The last Julian sample is still in the field menu. The other three routes follow the return to the room. The trial covers these emulator paths only. Unsupported titles and other menu combinations remain untested.

Seventeen settled selectors have pixel checks on all seven figures, the existing point masks and the English labels. Ten additional screenshots check the neighboring gear, Skills and Inventory displays. Screenshot comparisons exclude the moving portraits and, in the picker, the small glove area over the Armor heading. The names remain in the comparison.

## Reproduce

Run `python3 -B -m unittest tests.test_yew_equipment tests.test_yew_digits tests.test_ash_digits` for the recorded comparisons. To capture another run in an unused directory, use the following commands from the repository root. The driver starts at most two Mesen workers.

```python
from tools import yew_equipment as gear

base = gear.ROM.read_bytes()
image = gear.apply(base)
root = gear.ROOT / "repeat"
gear.replay(root, base, image)
print(gear.verify(root, base, image))
print(gear.gallery(root))
```
