# Equipment totals, item counts and shield previews

[Compare the Mesen captures](../work/saffron-menu/checked/index.html) · [Measurements](../work/saffron-menu/checked/checks.json) · [Overlay and verifier](../tools/saffron_menu.py) · [Shield handling](../asm/saffron_menu.asm) · [Recording driver](../tests/mesen/saffron_menu.lua) · [Tests](../tests/test_saffron_menu.py)

The private overlay takes the unsigned Equipment fields in E01–03 from the original 16-pixel digit cells to the approved 10-pixel pitch. This includes physical and magic defense totals, the weapon attack and armor previews, shield defense and evasion, and the item counts in the picker. The fixed-pitch masks are the same ones used for [the Inventory recipient panel](ash-digits.md). The changed fields use their existing colors. Names, headings, percent signs and the signed red or blue changes stay in their existing positions. The [earlier sign comparison](chestnut-equipment.md) remains separate.

The clean Anise control is `d1104c962a63f461bef0598c8a0b4dd0806dca080640fcc3dfa5d63bc9734822`. Applying this overlay alone produces `db140a8ebf8959259c8de9cf293ce5f61a08e3d9f1d2190b50865ecc3d894355`. The tests compare item slots 80, 81, 87, 95 and 169 with the local Steam Japanese, English and archive records. The menu continues to read its existing names.

## Local changes

The original calculation at C5:6714 and number formatter at C5:CBA8 still run. Equipment changes the tile references in the completed numeric packets. Tens move five dots right and units one dot left, with an extra dot of centering for 7. A single-digit value keeps its suppressed leading zero. A mask test covers every integer from 0 to 99. C5:68F4 and C5:6918 retain the stock signed changes and sign spacing.

The [earlier Equipment assembly](../asm/chestnut_equipment.asm) is assembled afresh and checked before moving it from the earlier trial location to 65:D000. The old location now has other readers. The overlay verifies the 65:D000–DCBF mirror against Japanese Rev 1, checks for existing direct references and pins the relevant formatter, graphics, signed and preview bytes. The recordings watch reads of the whole reserved window. All observed data reads there belong to the two predicted 1,216-byte copies. This does not rule out every untested indirect reader.

| Region | Contents |
| --- | --- |
| 65:D000–D16D | Equipment reader, map packet backup and restore |
| 65:D180–D1AB | Local formatter return and shield packet selection |
| 65:D200–D6BF | Original graphics for restoration |
| 65:D800–DCBF | Fixed-pitch graphics |
| 7E:3BEC–3C18 | Four temporary 11-byte native map packets and their terminator |

C5:6D27 and C5:6D92 draw shield values one cell left of weapon and armor values. Small Shield displays 10 and 40%, Great Shield 16 and 40%. Archfiend's Shield and Wondrous Bangle replace defense with the word **Evade** and display 0% or 99% below it. A lone percentage must occupy the first available backup record. Otherwise a leading terminator would prevent the original percentage map from being restored. The verifier checks all VRAM bytes, including the hidden map, when leaving directly from Wondrous Bangle.

The existing Inventory count branch remains first. Its fallback at 5E:0029 selects the compact packet only in ordinary field mode, command zero, map 5400, with a value below 100. The item panel hooks make the same checks. The secondary graphics transfer covers VRAM bytes 4320–47DF only while Equipment is active. Entering or switching a character loads digits. Exiting restores the heading graphics and the original map packets.

## Controller and display evidence

| Recording | Input and scope |
| --- | --- |
| normal, weapon | From power-on, Katarina removes Silk Shirt or returns while viewing the Greatsword. No item or stat writes by the driver. |
| limits | Supplies wide formatter arguments for 98 and 77 totals, 99 and 10 preview values, 10 and 99 counts, and two-digit changes. Removal is canceled. |
| guard, last | Supplies four shield IDs before opening the menu. One route continues to removal. The other exits with a lone 99% preview. |
| shoulder | Supplies five additional actor records with their starting gear. Eight actual shoulder presses exercise both directions and wraparound. |
| bag | The existing assisted Inventory route exercises the shared count code. |
| scan, sale, shields | The existing [shop routes](cinnamon-shop.md) supply a shop and bag on a controller save. They exercise equipment previews, buying, selling, cancellation, Inventory and return to the field. |

The seven standalone Equipment and Inventory pairs matched 12,547 sampled game states, 11,021 menu waits and 502 complete party and inventory snapshots. The verifier predicts the allowed digit references and graphics directly from each original VRAM sample. It compared 1,086 complete VRAM samples, including samples during the switches, and 101 whole screens. All 20 extra uploads completed inside vertical blank. Equipment entering and switching resumed display at scanline 253 and exiting at 239–241. The original frame sequence and active-display transitions matched.

The three standalone shop pairs matched 10,983 states, 1,368 number formatter calls, 663 existing transfers and 93 sets of VRAM, sprite RAM, palette, party, inventory and screen samples. The extra branch can delay the observed shop draw calls by up to 1,106 master clocks within the same frame. Both images wrote the display controls on the same scanlines. This comparison establishes the measured transitions and input handling on these routes. It does not imply instruction timing is identical.

Mesen can present a nearby animation frame in a screenshot. The Equipment verifier compares complete images with the predicted numeric ink and the adjacent blue tint from color math. It uses neighboring captures within two frames for moving sprites, with wider limits for the six-portrait selector and two repeated control captures. The standalone run used at most two frames of adjustment. The shop verifier requires a whole matching PNG. During field animation it can compare both sides at one common frame within three ticks of the sample, using repeated runs with byte-identical controller traces. All 93 original shop times had matching captures in the standalone run. The VRAM, palette, game state and party checks use the exact recorded ticks throughout. No regions of moving sprites are discarded.

## Reproduce

With the local Anise input, item database, original ROM, save fixtures and Mesen available, run the following in the project root. Use a fresh destination for new recordings.

```python
from tools import saffron_menu as s
control = s.base()
image = s.apply(control)
root = s.ROOT / "repeat"
s.replay(root, control, image)
s.gallery(root, control, image)
```

Use `s.verify(root, control, image)` to recheck an existing recording without writing files. For a combined build the control must include every other change in the candidate. The verifier requires the candidate to equal the overlay applied to that exact control. The command `python3 -B -m unittest discover -s tests -p 'test_saffron_menu.py'` also checks collision rejection, the signed fields and the complete two-digit range. The recordings do not establish natural recruitment or shield acquisition, all possible parties or other emulator cores.

## Combined Saffron comparison

The [combined A gallery](../work/saffron/timed/A/equipment/index.html) and [checks](../work/saffron/timed/A/equipment/checks.json) use `857b9e1e` as the combined control and `20b79fbe` as the combined trial. All ten primary traces on each side match their respective standalone traces byte for byte. All seven Equipment and Inventory blanking logs match their standalone counterparts as well. The nine settled character panels agree with the original attack and armor data, and the shield numbers match the original shield records.

Mesen initially returned two poses for Sarah at tick 9150 after leaving Equipment, within x64–95 and y254–285 on the 512-wide image. The first trial PNG already matched the original standalone control at that tick. A fresh pair compared all 65,536 video RAM bytes, 544 sprite bytes and 512 palette bytes on **each** frame from 9138 through 9162. Every byte matched. The independent repeat also supplied identical complete PNGs at 9150. The extra selector recording is part of fresh replays. Early trial recordings without those extra observations retain their original phase checks. After the shop exits, walking sprites in Inventory and the party menu also required repeated observations. All 93 shop-route screenshots had full matches at their original ticks, including those post-shop frames. The verifier still requires the primary captures to match throughout the active shop.

To recheck the local combined capture, use the original control and trial files beside the recording.

```python
from tools import saffron_menu as s
path = s.r.WORK / "saffron/timed/A"
report = s.verify(path / "equipment", (path / "no_menu.sfc").read_bytes(),
                  (path / "test.sfc").read_bytes())
```

## Imported aliases on three cores

The file named `status.png` in the Myules save test actually shows Equipment. For example, compare [the earlier Snes9x frame](../work/myules-saves/aliases/snes9x/0/status.png) with [the new one](../work/saffron/timed/A/batteries/snes9x/0/status.png). The three numbers are 2 physical defense, 2 magic defense and 7 weapon attack. The first two glyphs move one dot left and the narrower 7 moves two dots left.

[The import check](../tools/saffron_imports.py) starts with the original alias frames, reads the digit masks from Rev 1 and recovers the unprinted background from the old party screen. It reproduces the original Equipment image first, then draws the three digits at their expected positions and compares the entire 512 × 224 RGB image. This includes the exposed wallpaper and the color math on the blue weapon row. The bsnes core blends adjacent columns. The check derives those color levels from the old 2s using the corresponding unfiltered bsnes2014 background and requires the known levels. No candidate pixels enter that derivation.

All eight imports on each of Snes9x, bsnes and bsnes2014 passed for timed A. Exactly 91 pixels changed per image on Snes9x and bsnes2014, and 124 on bsnes. The three native writes and reloads also passed the original save checks. The [tests](../tests/test_saffron_imports.py) reject a single changed color bit, including inside the new numerals. The original Redwood check still requires identical PNGs by default and passes on Redwood itself. Only the optional Equipment screen comparison is different for this overlay.

```python
from tools import saffron_imports as s
path = s.p.r.WORK / "saffron/timed/A"
report = s.verify(path, s.p.r.sha((path / "test.sfc").read_bytes()))
```
