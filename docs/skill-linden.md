# F06 · The mark beside Everfrost Crystal

The [review image](../work/aspen3/final/148.png) comes from a test that puts eight skills directly into Khalid’s equipped list. The first two IDs miss the game’s category lookup. A leftover coordinate reaches the number renderer, producing both **ジ4** beside Everfrost Crystal and **14** beside Folk Song. Neither display establishes a WP cost.

The new forced Aspen capture matches every pixel and all 128 bytes of Khalid’s record in the original F06 recording. The original Japanese cartridge reproduces both values. No ROM, original replay or save edits are needed. Keep this image as a check of the skill names and exclude these two costs from digit reviews.

[Japanese gallery](../work/skill-linden/japanese.html) · [Aspen gallery](../work/skill-linden/aspen.html) · [Recorded results](../work/skill-linden/results.json)

## What the game draws

1. The nine category icons at the right of the list share an X coordinate. At C5:445C the game loads 90 hex, or 144 decimal, and stores it at 7E:0608. The writer trace records C5:4460 immediately after the store.
2. For each equipped skill, C5:4839 calls C5:46C5 to search the category lists at FE:3800. On a match the game reads the cost byte at FE:0F0D plus 14 times the skill ID. For the numerical rows tested, the low five bits replace the old value at 7E:0608.
3. Everfrost Crystal (148), Folk Song (149) and Power Slash (39) miss all 16 iterations. Execution reaches C5:46EE with X = 0010 and Y = 01A6, then returns with 7E:0608 intact. The matching data record read at C5:4719 never runs. The caller copies the leftover byte to 7E:0641.
4. C5:48CE sends 144 to the two-cell number routine at C5:CBA8. Dividing by 10 yields 14 and a remainder of 4. The first column uses the quotient as a glyph index without restricting it to a single digit. The game schedules tiles 203A and 203C for ジ, then 2012 and 2014 for 4. The queue already contains the mark before the screen refresh.
5. The division routine at C5:F744 leaves the quotient 14 in 7E:0608. Folk Song also misses the lookup, so its row prints 14. The same two rows appear if the test reverses the skill names.

The [Japanese trace](../work/skill-linden/japanese/costs.tsv) and [Aspen trace](../work/skill-linden/aspen/costs.tsv) agree byte for byte. At tick 14103 each row records the frame, instruction address, zero-based slot, decimal skill ID, decimal 0608 and 0641 bytes, X, Y, the PC after the last write to 0608 and the queued transfer where present.

## Controls

| Page | What changed | Result |
| --- | --- | --- |
| [Natural](../work/skill-linden/aspen/natural.png) | Controller input only after boot | Parry, Artful Slash and Sweep draw 0, 2 and 0. All three category lookups succeed. |
| [Forced](../work/skill-linden/aspen/forced.png) | Same eight IDs as F06 | ジ4 and 14 appear in the first two rows. |
| [Swapped](../work/skill-linden/aspen/swapped.png) | Reverse IDs 148 and 149 | The mark stays in row one. |
| [Two digits](../work/skill-linden/aspen/double.png) | Put Golden Dragon and Monsoon Slash first | Both lookups succeed and both tens cells show 1. The full values are 12 and 10. |
| [One digit](../work/skill-linden/aspen/single.png) | Put Cross Slash and Riptide first | Both rows now write blank tiles 2000 for the tens and show 4. The three unsupported IDs at the bottom inherit zero. |
| [Power Slash](../work/skill-linden/aspen/power.png) | Reproduce the first [club test](tech-more.md) page | ID 39 in the first slot also displays ジ4. |
| [Restored](../work/skill-linden/aspen/restored.png) | Restore all eight original slot bytes | All three original costs return. |

Only the middle five pages use injected lists. The opening does not give Khalid either of the two 4 WP skills. Those controls exercise the ordinary lookup with test IDs. We have no evidence of this pattern from an unmodified loadout, or that every special technique is inaccessible through all normal routes. This study covers the F06 cost fields. The separate intermittent icon and cost issues in other assisted tests remain independent.

## Reproduce

Run `python3 -B -m unittest discover -s tests -p test_skill_linden.py`. The five tests cover the lookup paths, slot order, tile pairs, trace and original source checks. The [Mesen driver](../tests/mesen/skill_linden.lua) changes only the eight equipped IDs at 7E:F237–F23E after the natural page. It records the game’s own transfers, VRAM and screenshots.

Use a new folder for each cold boot. To recheck a retained recording, omit the replay line.

```python
from tools import skill_linden as f

for label, image in (("japanese", f.r.rom_bytes()), ("aspen", (f.r.WORK / "aspen3/test.sfc").read_bytes())):
    folder = f.r.WORK / "skill-linden-replay" / label
    f.replay(folder, image)
    print(f.verify(folder, image))
    f.gallery(folder, folder.with_suffix(".html"))
```

For each cartridge the [verifier](../tools/skill_linden.py) checks 282 events including 46 lookups, eight misses and seven full Khalid records. It checks the queue for each of the 46 numeric transfers. It also checks both 16-pixel columns independently in the final tilemap and screenshot for all 56 slots, including the ten empty slots.
