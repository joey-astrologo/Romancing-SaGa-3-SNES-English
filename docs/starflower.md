# Starflower · Anna’s spell lessons

[Before and after](../work/starflower/index.html) · [Recorded evidence](../work/starflower/verified.json) · [15 tests](../work/starflower/tests.log)

Ten SFC scripts use 25 Steam records. These windows are shared between Anna’s lessons and the four fusion scrolls. The chest conversations themselves and the other topics are story work. The remaster’s additional serum option is absent from the six-way SFC dispatch.

| SFC | Steam | Screen |
| --- | --- | --- |
| 984 | 68752, 68763, 68765, 68767 | Greeting and three early choices |
| 985 | 68787–68797, odd lines | Six later topics |
| 98C, 98D, 98E | 69031, 69041, 69043, 69045, 69047, 69060 | No scrolls, four spells and missing scroll |
| 990 | 69081, 69092 | Galaxy and Genbu positions |
| 991 | 69117, 69130 | Crimson Flare and Power Raise positions |
| 992 | 69155, 69171 | Light Wall and Tri-Anchor positions |
| 993 | 69193, 69206 | Tempest and Power Raise positions |
| 99E | 69403 | Powerful spells before the shop opens |

The [compiler](../tools/fusion.py) compares each passage with both local Steam columns. Light Wall reads ５０％ in the SFC and ６０％ in remastered Japanese. English says “halves” and agrees with the original SFC wording. We left that wording intact. The extra pause in Light Wall preserves the SFC split before the formation. The Matriarch explanation has the additional page from Steam. Script 98F is a separate four-byte record outside both the menu targets and spell instructions. It remains for the field inventory.

## Checks and limitations

The [Mesen fixture](../tests/mesen/fusion.lua) enters 984 at Julian’s first field line. It sets the topic and scroll availability flags for each run. The remaining choices go through the original menu dispatcher. The first menu takes two extra frames on the early visit or 18 on the later visit. The second dispatch is 12 frames later overall. The buttons are timed from the opening of each menu. Checks compare the chosen rows, the scripts called, the 4-byte skill field at 7E:F52E, the scroll flag byte, diagram exit and 69,248 foreground pixels across eight pairs of runs. Each spell adds the same single bit as before. Both unavailable cases leave the field unchanged. Continue to check natural visits and scroll acquisition during Phase 7.

The [shared field encoder](../tools/field_blocks.py) uses the actual window width for automatic line breaks. Treating a 13-block text budget as a 14-block window split the last line of Tempest. [Failed trial](../work/fusion/entry/3be5aa7c/3/page2.png) · [Corrected capture](../work/fusion/entry/088b1262/3/page2.png). A final row that would cause scrolling is rejected. The allocator uses aligned free space from the cartridge audit and preserves the selector, marker and separator checks of the bank 73 reader.

Run `python3 -B -m unittest tests.test_fusion tests.test_training` for the retained checks. Use `python3 -B -m tools.starflower` to verify and stage the private pair. For fresh evidence set tools.fusion.ROOT to an unused folder and call tools.fusion.capture on Meadowsweet and Starflower.
