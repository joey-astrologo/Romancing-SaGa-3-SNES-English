# Battle items in Sinon Forest

[Paired screenshots](../work/item-forest/index.html) · [Snes9x driver and verifier](../tools/item_forest.py) · [Tests](../tests/test_item_forest.py)

The eight private Cypress item labels preserve the first fight's item use, damage, equipped slots, bag quantities and rewards on these routes. **Standing still after closing the menu can lead to a different second fight.** Six routes change a roaming enemy record. Five of those load different enemy groups during the recorded interval. Panacea changes movement without a second battle before recording stops.

## Same controller input

The pre-items control `9b420b13` starts from the private help packet and restores only the potion changes from the weapon baseline, then recomputes the checksum. It retains the English equipment, inventory and other menu changes. The trial is the joined Cypress `caca8236`. Controls and trial run serially in Snes9x 1.63 af870e0 from power-on with FF save memory. Frame numbers identify the state immediately before running that frame, while screenshots show the frame after it runs.

At frame 9,600, the fixture replaces Julian's four equipment slots at `7E:F047` with the tested item, Longsword, Broadsword and an empty slot. It puts a separate two-item reserve in the vacant stack at `F32A`. The three attack items also get a pre-battle change to Julian's third stat at `F020`, from 17 to 49, to exercise an earlier turn. The fixture writes nothing during battle or on return. The first fight has five active party members and three enemies with 74, 88 and 88 HP.

- The five recovery or status items select Julian, who has 75 HP. These cases test targeting, use, spending and persistence. The [earlier assisted recovery checks](item-potions.md) cover injury.
- Faerie Stone uses target indices 80, 81 and 82 in hex. The third enemy is already down. The first two enemies go from 74 and 66 HP at 11,789 to 0 and 66 at 11,790 and 0 and 3 at 11,791. Depleted HP alone cannot establish excess damage. The existing Steam help uses the singular “an enemy.” Keep that line for editorial review in light of the group behavior.
- Celestial Dust and Everfrost Crystal select index 82. That target reaches zero HP before Julian's action. The live target changes to 80 when the item is spent. At frames 11,933–11,934 the first enemy drops from 74 to 0, the other survivor stays at 60.

The battle slot at `2347` empties in the action and the field slot at `F047` empties during the victory sequence. All routes keep the adjacent weapons, two reserves and any observed drop. Real buttons open Equipment, return to the party, open Inventory, then close both menus. No further input is sent. The table gives the first subsequent reload of Julian's four equipped slots into the combat record, with each enemy's HP 50 frames later. This marker is distinct from contact and the first command frame.

| Item | Spent | Field slot empty | Field event B44 | Pre-items next load and HP | Cypress next load and HP |
| --- | ---: | ---: | ---: | --- | --- |
| Balm | 11890 | 14261 | 14387 | none | none |
| Quality Balm | 12133 | 13570 | 13696 | 15823 · 74 | 15459 · 74, 110, 110 |
| Supreme Balm | 12133 | 13630 | 13758 | 15571 · 74, 88 | 15155 · 74, 110 |
| Panacea | 12133 | 13391 | 13517 | none | none |
| Depetrifier | 12133 | 13360 | 13486 → 13485 | 15375 · 74, 88 | 15199 · 74, 110 |
| Faerie Stone | 11747 | 12374 | 12499 | 14186 · 74, 74 | 14186 · 74, 74 |
| Celestial Dust | 11890 | 13451 | 13577 | 15848 · 74, 88 | 16018 · 74, 74, 88 |
| Everfrost Crystal | 11890 | 13302 | 13429 | 15318 · 74, 88 | 15374 · 74, 110 |

The first discrepancy in the 128-byte field record at `DA20` appears before opening the menu for Quality Balm and Depetrifier. For Supreme Balm, Panacea, Celestial Dust and Everfrost Crystal it first appears after the final B press. For Supreme Balm the sampled battle RNG cursor at `0914`, commands, battle records, party, event and coordinates agree through 14,978, while the roaming record starts to differ at 14,900. Depetrifier shows differences in scratch during the field reload and event B44 resumes one frame earlier. No first battle ends later in these recordings. The test makes no general performance guarantee.

## Japanese one-frame control

Two Japanese Rev 1 boots use the same assisted Supreme Balm loadout. This is an independent pair. The script timing and opening formation differ from Cypress. The Japanese comparison has 74, 88 and 110 starting enemy HP, spends the balm at 11,837, clears the field slot at 14,441 and returns to B44 at 14,568. All recorded fields agree through the start of frame 15,648. Only the final B press changes, from 15,648–15,651 to 15,649–15,652. The next battle loads on 17,009 with enemy HP 74, 74, 88, 110 or on 16,278 with enemy HP 74, 88, 110. This demonstrates sensitivity to timing in the Japanese game. It leaves the exact cause of the same-input difference on Cypress open. No seed or RNG state is forced.

## Recheck

The recorded histories cover 124,712 frames from 9,300 through 2,570 frames after the reference return. Each compressed sample covers 6,872 bytes including the party, combat records, commands, random cursor, event, coordinates and `D000–DFFF`. Both complete histories and the decoded pixels of 224 screenshots are pinned. The verifier also checks the English Bold ink and outline, neighboring screen pixels, equipment and bag states, target sequence, timed events and the known follow-up differences. A successful recheck reproduces the timing discrepancy. The local HTML links the original PNGs.

Run the checks from the project root with the local recordings present.

```sh
python3 -B -m unittest tests.test_item_forest
python3 -B -c 'from tools import item_forest as a; print(a.verify()); print(a.gallery())'
```

For a fresh serial run install the same Snes9x core and retain the private inventory, help packet and Cypress images. Use a fresh destination.

```sh
python3 -B -c 'from tools import item_forest as a; print(a.replay(a.r.WORK/"item-forest-new",(a.r.WORK/"cypress/resume.sfc").read_bytes()))'
```
