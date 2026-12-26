# Nigella · Muse’s house and Loanne palace

[40 screenshots](../work/nigella/index.html) · [Measurements](../work/nigella/verified.json) · [Full-party variants](../work/foxglove/paired/index.html) · [Staff comparisons](../work/orchid/staff/paired/index.html)

The private 8 MiB image builds on Anemone. Its 12 changed scripts include 27 active Steam records. The two replies 66873 and 66879 in 554 already counted in the opening tracker, so coverage rises by 25 records and 11 scripts to 974 and 356 respectively. Text uses Bold. Bank 4F adds 702 marked glyph commands, bringing its total to 1,062.

| Scripts | Changes | Evidence |
| --- | --- | --- |
| 54F, 550, 551, 554 | Gon goes after Mitch, the party offers help and Charl explains the danger | 17 paired visits, 216,945 frames on each side and 280 English text captures. Thomas’s normal and delayed answers use controller inputs. The other 15 visits set up party sizes or alternate speakers. |
| 444–447, 449, 44A, 44E, 450 | Palace staff, a personalized remark, a three-answer question and Cancel | 17 visits, 13,095 frames per image. All 57 English captures and traces on the combined image match the standalone trial. |
| 57D, 57C | Earlier rescue and gate scripts in their actual rooms | Three victories, both jumps, all seven panels and the return to Old Town. Both builds match in all 24 captures on the dungeon leg. |

The A button advances the long remark in 446 twice more. The fireplace on exit matches the control two samples earlier. Party and event results match. The question in 447 follows Steam, which leaves out the Japanese vocative. Script 44F and other branches remain open. The [dungeon screenshots](../work/nigella/index.html#battle) show Charl’s name, his aiming command and the かまいたち and 鬼火 target labels still in Japanese.

## Reproduce the controller route

Run tools.nigella.story() in an unused recording folder via the module’s FINAL setting. Each Snes9x run starts with Thomas named Luna. The controller tape resumes its own unchanged frame 150060 from the Muse visit. It holds Y with Right for 60 ticks to cross the gap, approaches the boy from the left, then holds Y with Left for 96 ticks on the way out. No actor, party, inventory or quest writes are used. The scene activates at 159484. The gate sequence begins at 168573 and control returns at 169374. Quest stages advance from 46 through 47 to 48 in hexadecimal. The party returns from two to one and funds rise from 2,620 to 2,624.

The test compares 19,711 frames of route, timing, funds, party and quest data. The old and new script end pointers differ while the opening conversation is still in memory. From the third rescue page through the last capture only four bytes differ in each saved WRAM sample. The three row pointers at D502–D507 have shifted by 0040 each. The test checks the complete expected values at each sample and all other bytes. All seven panels also match the expected pixel positions independently.

Run `python3 -B -m tools.nigella_stage --stage` to recheck the recordings and rebuild the private pair. The stage checks routing, names, saves and the round trip from unheadered Japanese v1.1. The [overall report](../work/cumin/progress.html) keeps the Cumin opening audit separate from these later branches. Hardware testing remains deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Nigella-ExHiROM.sfc) | `d5c3071fa311d3a951a8bc72eaac2cc1a0e08eb3a35b474a9e37e38995e8284a` |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Nigella-ExHiROM.ips) | `e50bfee39c924d2fbee4eae076791302d21daf33ad04e43310c2b668450a9afb` |
