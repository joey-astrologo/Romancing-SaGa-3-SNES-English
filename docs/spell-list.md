# Six schools in the Spells menu

The [local gallery](../work/spell-list.html) shows 42 paired menu captures. Thomas gets a different seven-spell list for each school during testing. This setup is exclusive to the emulator script. The patch leaves the player’s learned spells alone.

## Wording

SFC skill IDs 170–211 have Japanese names that match the corresponding remaster names in `skill_review`. The title uses the English value of that matched row. The description is a short English adaptation of the SFC and remaster help, constrained to the original line breaks and cell counts. The SFC and remaster IDs differ, so a numeric join would misidentify spells. [Squall](spell-menu.md) still uses the prior Atlas path.

| SFC slots | First spell | Last spell |
| --- | --- | --- |
| 170–176 | Wind Dart | Dragon's Descent |
| 177–183 | Air Slash | Revive |
| 184–190 | Stone Bullet | Hypergravity |
| 191–197 | Squall | Hasten Time |
| 198–204 | Sunshine | Parhelion |
| 205–211 | Shadow Bolt | Shadow Servant |

## How it fits

The new dispatchers at C5:2945 and C5:2993 enter a shared reader at EB:F300. They intercept C5:D7A3 and C5:DDA0 and return to the previous Atlas handlers for unrecognized bank, pointer or cell count. The lookup table at EB:F500 stores 41 name records and 68 help records. Each contains a two-byte source pointer, cell count, 24-bit graphics pointer, strip count and final scanline. The compiler stores Bold ink in eight-pixel vertical strips, largest fields first, within the ranges listed in `tools/spell_list.py`. The new labels begin at column zero of their slot. Squall retains the prior one-pixel inset.

An early experimental version composed glyphs while drawing the menu. It could miss a transfer on a full page. Pre-rendering the masks during the build leaves the native transfer and frame scheduling intact. The live reader clears unoccupied strips and scanlines and writes only the foreground plane.

## Paired verification

The two Mesen boots follow Julian's opening, clear Thomas's six school levels at $F1AA–F1AF and place seven spell IDs into $F1BF–F1C5. His eighth slot stays empty. Each page uses ordinary controller input to move through every row and wrap to the first. This tests the menu layout and displayed cost against an identical control. The artificial levels can change the cost itself, so the screenshots do not establish normal character costs. The replay does not test learning spells, battle announcements, targeting or casting.

The combined Relay trial beginning `9db767a3` passed all 340 trace rows at matching frames. Its 119 draw calls include each name, one or two help lines per selection and the repeated first spell on each wrap. Every call must produce the expected contents of the 1,920-byte staging buffer. All 48 paired screens check actual ink and surrounding pixels, plus Thomas’s 128-byte party record. Four pairs differed in Thomas's walking pose. The verifier permits only three reviewed animation frames in that portrait region.

A supplementary diagnostic from a local pre-menu checkpoint filled all eight slots. The first list used IDs 176, 211, 172, 179, 173, 195, 194 and 192, the eight widest new names. A second list mixed the original and new handlers with IDs 191, 176, 211, 195, 172, 179, 208 and 188. Both pages matched on every name, selected description, cursor and cost across 18 pairs including wraps, with two portrait phase differences. This separate stress check is outside the 48-pair cold-boot suite.

Run `python3 -B -m unittest discover -s tests -p test_spell_list.py` to check the generated records, packed masks, ROM boundaries, remaster coverage and expected cursor order. Reproduce the six-school replay in a fresh output folder with the following commands.

```python
from pathlib import Path
from tools import atlas_build, spell_list

base = atlas_build.build()[1]
image = spell_list.apply(base)
root = Path("work/spell-list-replay")
spell_list.replay(root, base, image)
print(spell_list.verify(root, base, image))
spell_list.gallery(root, Path("work/spell-list.html"))
```
