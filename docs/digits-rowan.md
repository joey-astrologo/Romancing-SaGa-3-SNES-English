# Equipment WP and MP

[Compare WP readings](../work/rowan4/tech/index.html) · [WP and MP crowns](../work/rowan4/crowns/index.html) · [Spacing study](../work/digits-rowan/spacing.html) · [Crown placement study](../work/digits-rowan/crowns/index.html) · [Three-digit alternatives](../work/digits-rowan/crowns/wide.html) · [Earlier LP work](digits-hazel.md)

The Equipment screen now labels technique and spell points **WP** and **MP**. Both abbreviations start four pixels after the crown. WP uses the same high-resolution digit shapes and ten-pixel pitch as HP and LP. MP retains the earlier 16-pixel spacing. The current WP value ends near the original slash. The first digit of a one- or two-digit maximum starts near the slash at X 402. For three digits the mask starts at X 400. The approved layout is **option B in the spacing study**. On Julian's 9/9 and Khalid's 26/26 there are five empty pixel columns on each side of the slash. The narrower 1 in Ellen's 9/10 leaves two extra empty columns.

| Current and maximum | Hazel gaps, left and right | Rowan gaps, left and right | How observed |
| --- | --- | --- | --- |
| 9/9 | 6, 38 | 5, 5 | Julian, ordinary |
| 9/10 | 6, 24 | 5, 7 | Ellen, ordinary |
| 26/26 | 6, 22 | 5, 5 | Khalid, ordinary |
| 10/100 | 6, 8 | 5, 5 | Thomas, assisted |
| 255/255 | 6, 6 | 5, 3 | Monika, assisted |

The [controller-only route](../tests/mesen/digits_rowan.lua) starts from reset. The six readings are 9/9, 9/10, 3/3, 11/11, 26/26 and 0/0. A final Down press returns to Julian. The [second test](../tests/mesen/digits_rowan_assisted.lua) supplies temporary point totals at frame 13430. It exercises zero, the quarter threshold, two- and three-digit values and a wrap back to 0/9. These include synthetic limits.

## Clearing the crown

The previous English label started at X 288. The crown occupies X 268–299 and covered the beginning of Tech or Spell. The assisted party replay reproduces the old overlap on Sarah, Khalid and Monika. The [approved placement](../tools/rowan_crowns.py) moves both labels to X 304. The last of each label's three tiles was blank. Moving that blank to the first position lets the crown occupy its original location. The verifier pins both words and every crown to the reviewed pixels. It checks both halves of the WP and MP tilemap on each frame, including switches and the full redraw comparison.

The cartridge stores the replacement letter masks at FD:73F0–746F and changes the map entries at FD:7772 and FD:777B. The first 352 bytes of the shared profile graphics stay intact. No new code or storage is required. Menu tests also check any remaining equipment graphics in the first three row buffers of each Skills and Spells page.

The [cartridge comparison](../work/rowan4/crowns/index.html) changes just these two labels. Each side boots independently and records its own checkpoint before the two temporary point changes. The game draws every pixel. The normal actor data, selected spell and technique numbers, colors, frame numbers and matching party bytes are checked against the control. At 255/255 the WP label leaves 32 blank pixels before the current value, and MP leaves 19.

[The separate study](../work/digits-rowan/crowns/index.html) uses temporary values on Katarina's Equipment panel. The Japanese Rev 1 and English runs each show a Tech crown at frame 8050 and a Spell crown at 8230. The two layout tests change video memory only. Both put the label at X 304, four blank pixels beyond the rightmost crown column. The first keeps Tech and Spell, the second shows WP and MP. The tests preserve the Japanese crown pixels and the original English number positions.

The [three-digit comparison](../work/digits-rowan/crowns/wide.html) repeats both displays at 99/255 and 255/255. The latter stresses the full width of the byte field. With Tech and Spell at X 304 the remaining gaps between label and current value are 33 and 27 pixels respectively for 99, then 23 and 11 pixels for 255. Spell still uses the original 16-pixel digit spacing. The [assisted replay](../tests/mesen/digits_rowan_crowns.lua) supplies four temporary actor bytes before each visit. The [verifier](../tools/digits_rowan_crowns.py) checks the overlap against fixed captures, both point totals and their colors, the Japanese crown pixels, the complete English glyphs in each preview and all neighboring pixels except the walking pose. These 16 captures use Japanese Rev 1 and the standalone Tech plus relocated HP build.

## Rendering and shared storage

The [builder](../tools/digits_rowan.py) keeps the shared eleven-cell profile source intact. The eighth and eleventh cells are identical blanks. Equipment uses the eighth twice, skipping the eleventh during its first upload. The map still displays all 38 original label cells. Tests reconstruct all 38 from their new references. All 28 titles and all three sex variants fit the same 3,072-byte transfer. Confirmation continues to read the first 352 bytes at FD:7290 directly.

The [renderer](../asm/digits_rowan.asm) reads offsets 1A and 1B of the selected actor. It reuses the HP renderer to stage both masks, then draws the actual HP value. For a single-digit maximum it draws a temporary three-digit value with the target in the middle, retains only that digit and clears the unused columns. This also preserves a single 0. The original game evaluates the palette with C5:D6AB. Current Tech keeps the red and blue warning colors. The direct switch skips the old Tech writer and rejoins the original Spell draw.

| Bus address | Bytes | Role |
| --- | ---: | --- |
| E1:5DC1 | 62 | Dispatch and three-digit draw |
| E1:58C4 | 58 | Compact one- and two-digit maximum |
| E3:FCE1 | 26 | LP and Tech palette calls |
| D2:FFDE | 34 | Two number records with terminator and padding |
| FD:77D2 | 42 | Label expansion and single-digit setup |
| CC:E9DE | 22 | Copy both Tech records to the queue |

All six slots preserve the first FF in their respective runs. The initial overlay ends at 119 hex bytes in its map queue. Direct switches transfer 1,152 bytes. The first English upload remains at input +9. Each subsequent direct switch uses the previous complete HP, LP and Tech masks through input +2 and the new ones from +3. The switch comparison also checks the old full redraw path, where the game counts two fewer playable frames per switch. Regular paired trials require exact equality of all 1,024 party bytes, including elapsed time.

## Restoring a sprite stream

The data behind the E2:8000 pointer table consists of compressed images. Its FF bytes can be literal image content. Early Tech experiments used two slots inside these streams. The retained version uses none. The older HP selector also occupied 68 bytes in sprite 0D. [Its relocation](../tools/rowan_hp.py) restores the original 68 bytes at E2:96BE, keeps the helper intact at ED:5F60 and changes the destination of the long jump at EA:4BF1. Tests compare the full 0D span to Japanese Rev 1, check both versions of the caller by hash and preserve the unrelated controller paths.

The [CPU fixture](../tests/mesen/digits_rowan_range.lua) supplies each raw byte in each Tech slot, pairing current N with maximum 255−N. It checks 256 pairs, all HP, LP and Tech masks, palette words, stack, registers, scratch and surrounding memory. It is separate from the playable image. The full avatar comparison against Hazel includes all eight protagonists, the decline path and the eight-letter custom name. A standalone Hazel plus Tech and restored HP build verified those 13 profile frames with SHA-256 `8d7dd9c0b4949c02daa604ff5ab5434064c44cb965378f8d8976c0d4c06df6c8`.

## Reproduction

The integrated image is `8f3339f39e014a994b900ffd7bb7f6bd70d3c9b8557c8d34c32f18ec145b8732`. Its spacing and label control is `62bc2df6b995e5a5a90710efcd2b59d439e0601055d4898df94ef65fb2988174`. The separate crown control is `b711a050e4e6a51c01ffb19bce1f58e88e87c6fbdafa2e51b335daed94209791`.

Run `python3 -B -m unittest discover -s tests -p test_digits_rowan.py` and `python3 -B -m unittest discover -s tests -p test_rowan_crowns.py` for offline checks. For the integrated comparison use the final build tuple as `trial` and the original Hazel tuple as `parent`.

```python
from tools import digits_rowan as tech, regression as r, rowan_crowns

folder = r.WORK / "rowan-tech-new"
base = tech.control(parent, trial)
image = trial[1]
tech.replay(folder, base, image)
print(tech.verify(folder, base, image))
print(tech.range_test(folder / "range", image))
tech.gallery(folder, folder / "index.html")

folder = r.WORK / "rowan-labels-new"
base = rowan_crowns.control(image)
rowan_crowns.replay(folder, base, image)
print(rowan_crowns.verify(folder, base, image))
rowan_crowns.gallery(folder, folder / "index.html")
```

Use `tech.Switch.replay` and `tech.Switch.verify` for the separate full redraw comparison. Its control restores the three-byte call at C5:3C76. The ordinary control keeps the relocated HP renderer installed and reverses only the WP digits and WP/MP labels.

To replay the separate crown study, use a fresh folder. The first run for each cartridge records a checkpoint before either temporary point change. The remaining runs load only a checkpoint from the matching cartridge.

```python
from tools import digits_rowan_crowns as crowns, rowan_hp

standalone = tech.apply(parent[1])
standalone = tech._patch(standalone, rowan_hp.edits(standalone))
folder = r.WORK / "rowan-crowns-new"
crowns.replay(folder, standalone)
print(crowns.verify(folder, standalone))
crowns.gallery(folder, folder / "wide.html")
```
