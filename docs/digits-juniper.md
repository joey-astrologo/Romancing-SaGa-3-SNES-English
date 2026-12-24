# Equipment MP

[Compare 17 paired screens](../work/digits-juniper/one/index.html) · [WP and the two crowns](digits-rowan.md)

Juniper puts MP on the same ten-pixel pitch as WP. Thomas has 6/6 after the opening forest battle. The other five party members show 0/0. Both readings leave five blank pixels on either side of the slash. The original warning colors, the slash and the four-pixel gap between the crown and its label stay in place.

| MP | Empty columns before the slash | Empty columns after the slash | Evidence |
| --- | ---: | ---: | --- |
| 0/0 | 5 | 5 | Julian, controller only |
| 6/6 | 5 | 5 | Thomas, controller only |
| 2/10 | 5 | 7 | Ellen, assisted |
| 10/100 | 5 | 5 | Thomas, assisted |
| 255/255 | 5 | 3 | Monika and Katarina, assisted |

The assisted values exercise the full range of the display. They do not establish attainable character limits. The first six gallery pairs use the original party values. The next six temporarily set MP on those same six characters. Katarina's five tests supply point totals for one crown at a time and include two six-cell titles and all three sex markers.

## What changed

The [builder](../tools/digits_juniper.py) uses the [existing WP renderer](../asm/digits_rowan.asm) for both fields. The [scheduler](../asm/digits_juniper.asm) draws MP into the WP workspace, saves those tiles, then draws WP and HP. The regular palette evaluator still receives each pair independently. Equipment entry uploads 3,072 bytes, with the first English panel at input +9. A direct switch uploads 1,344 bytes at input +3. The native creation path continues reading the same first 352 bytes at FD:7290.

The first transfer fits in the original 48 cells. WP and MP each use one label cell. Blank map entries refer to the game’s normal empty tile, freeing another cell. The right half of maximum MP occupies the old padding after the sex marker. The title, HP and sex rows explicitly map all padding to blank. The game writes the lower half of a tile by adding two. For the native blank that would point at part of the numeral 0. The scheduler corrects those entries before making the queue visible to the transfer routine.

| VRAM tile IDs | Use |
| --- | --- |
| 200–217 | Title |
| 218–21F | HP |
| 220–223 | Sex marker |
| 224–227 | Last MP cell |
| 228–237 | LP |
| 238–247 | WP |
| 248–253 | First three MP cells |
| 254–2BF | 27 distinct label cells |

All ranges in the table are hexadecimal. The 320-byte code allocation at C1:D108 comes from [packing identical column edges](../tools/juniper_columns.py) in existing skill graphics. The helper at FD:7630 fits in the two unused label cells. No extra image banks are necessary for MP.

## Verification

The [standalone results](../work/digits-juniper/one/verified.json) cover 306 switch frames, 256 CPU pairs and five portrait checks. The five Skills and Spells comparisons against Rowan also passed all 539 draws and 264 screens. The test allows the recorded walking poses to change.

The [ordinary replay](../tests/mesen/digits_juniper.lua) starts from reset, switches through the entire party, wraps to Julian and returns to the field menu. The [assisted replay](../tests/mesen/digits_juniper_assisted.lua) checks red and blue values and two MP crowns. Together they compare 204 transition frames and the settled panels. Each comparison checks the map, DMA timing, all four number fields, the stat labels and the party data. The separate full redraw control allows exactly two ticks less play time per switch, matching the existing slower route.

The [portrait probes](../tests/mesen/digits_juniper_portraits.lua) load a checkpoint from the same cartridge as each replay. At 255/255 the final MP cell has visible ink, which makes an incorrect tile reference beside M, F or ? visible in the test. The tests compare the full title and sex mask and check the remaining picture against the corresponding control. All 28 title strings and three sex markers are also checked offline. The [isolated CPU test](../tests/mesen/digits_juniper_range.lua) sends every byte to both MP slots, reversing the two values for WP. It checks all 256 pairs, the exact palette and tile queue, the neighboring HP and LP fields, the stack, indices and surrounding sentinels.

| Cartridge | SHA-256 |
| --- | --- |
| Rowan | `8f3339f39e014a994b900ffd7bb7f6bd70d3c9b8557c8d34c32f18ec145b8732` |
| Packed control | `ab10a2d892679f884aa38346e53f0529252a4997fefe9d7df59dbea35a3fbb22` |
| Standalone MP | `319ca89cb0dc4e0d5edc26fa353c8e58748a6b4b38f9876e7058e9f7b74a645c` |

## Reproduce

Run `python3 -B -m unittest discover -s tests -p test_digits_juniper.py`. For fresh Mesen captures, choose a new output folder and use the verified Rowan build.

```python
from tools import digits_juniper as mp, juniper_build, juniper_columns, regression as r, rowan_build

rowan = rowan_build.build()
packed = juniper_columns.build(rowan)
trial = juniper_build.build(rowan)
image = trial[1]
control = mp.control(packed, trial)
folder = r.WORK / "juniper-mp-new"
mp.replay(folder, control, image)
print(mp.verify(folder, control, image))
print(mp.range_test(folder / "range", image))
mp.portraits(folder / "portraits", control, image)
print(mp.verify_portraits(folder / "portraits", control, image))
mp.gallery(folder, folder / "index.html", portraits=folder / "portraits")
```

For the separate redraw comparison, use `mp.Switch.replay` and `mp.Switch.verify` with the standard switch control. For the five Skills and Spells lists, pass `prior_panel=mp.prior_panel` to `skill_strips.compare_lists` with Rowan’s corresponding list captures as the reference. That comparison checks all untouched bytes left from the equipment panel while each successive name draw replaces one row.
