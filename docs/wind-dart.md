# Wind Dart in the Spells menu

[Side-by-side screenshots](../work/wind-dart/index.html) · [Recorded results](../work/wind-dart/report.json)

**Wind Dart displays 1 JP with the wind icon when granted by its school.** The [seven-name fixture](spell-list.md) instead places it in an equipped slot that the native menu does not expect to hold this spell. That explains the crossed swords and 22 on Japanese Rev 1, Hazel and the corrected Rowan build. No game or save changes are needed.

| Setup | Japanese Rev 1 | Rowan 8f3339f3 | Result |
| --- | --- | --- | --- |
| Set the wind school to level 2 with eight empty manual slots | [School row](../work/wind-dart/japanese/school.png) | [School row](../work/wind-dart/rowan/school.png) | Blue 1 with wind icon |
| Clear school levels and force IDs 170–176 into slots | [First row](../work/wind-dart/japanese/170.png) | [First row](../work/rowan4/spells/170.png) | Black 22 with crossed swords |
| Clear school levels and force Snooze before Wind Dart | [Second row](../work/wind-dart/japanese/shift.png) | [Second row](../work/wind-dart/rowan/shift.png) | Black 0 |
| Restore Thomas’s actual record | [Squall](../work/wind-dart/japanese/restore.png) | [Squall](../work/wind-dart/rowan/restore.png) | Blue 1 with water icon |

The wind-school test changes Thomas’s school level in emulator RAM. It leaves the spell selection, row, number, icon and text to the game. The separate controller-only [Hazel](../work/rowan4/natural/control/Thomas.png) and [Rowan](../work/rowan4/natural/trial/Thomas.png) runs show Thomas’s ordinary Squall entry with no list manipulation. This checks display only. It does not follow a purchase, learn Wind Dart on a normal adventure or measure a battle deduction.

## What the original code does

* C5:54CD checks six school levels. C5:5314 selects the basic spell using the six IDs AA, B1, B8, BF, C6 and CD at C5:530E. C5:5334 draws those rows separately. C5:53B4 uses tile 0006 for the blue 1. This path never calls the ordinary equipped-row cost lookup for the starter. Each starter also has a cost field whose low five bits equal 1.
* For the assisted first page the script clears the levels at 7E:F1AA–F1AF and inserts seven IDs starting at 7E:F1BF. The first ID, AA, is absent from all 16 category scans at C5:46C5. The trace hits C5:46EE with X=0010 and Y=01A6. The caller at C5:483C reuses values in temporary memory. The last writer of the icon field 0607 was the name graphics pointer update at C5:DE58 on Rev 1 or EB:F377 in English, leaving 02. The update at C5:5360 left hexadecimal 16 in 0608 from clearing rows, which becomes 22 in decimal. Mesen records these writes at the following instruction.
* When Snooze comes first, Wind Dart takes the 0 left by the previous number formatter. Neither injected value measures an actual spell cost.
* In [discarded trial 30cd4df8](../work/rowan3/spells/170.png), an instruction at FE:38FE used the operand AA at FE:38FF. The sixteenth category read it as a match, returning group 15, icon 1F and a black 1. The [wallet relocation](wallet-english.md) restores that byte. The [native table checks](rowan-audit.md) prevent future changes there.

## Reproduction

The [fixture](../tests/mesen/wind_dart.lua) uses the original controller schedule for the first assisted page. The [checker](../tools/wind_dart.py) verifies the complete Thomas record, all 76 trace rows, each visible icon and number, and surrounding pixels outside Thomas’s portrait, name, spell names and help text. It maps the two known graphics pointer writer locations before comparing traces. The Rowan first page is pixel-identical to the integrated 170.png. Hazel differs only in Thomas’s walking pose. The earlier trial changes the first icon and digits.

The report uses existing Hazel, intermediate Rowan and final Rowan captures in the local workspace. The optional capture command records Rev 1 and final Rowan sequentially in a fresh directory. All screenshots are embedded in the resulting HTML.

```sh
python3 -B -m unittest tests.test_wind_dart
python3 -B -m tools.wind_dart work/wind-dart
python3 -B -m tools.wind_dart work/wind-dart/replay --capture
```
