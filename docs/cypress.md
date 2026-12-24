# Cypress · battle item timing investigation

[Local gallery](../work/cypress/fixed/index.html) · [Initial matrix](../work/cypress/fixed/verified.json) · [59 focused tests](../work/cypress/unit.log) · [Builder](../tools/cypress.py)

**Research only.** The cartridge with SHA-256 `caca82367123013bfcc97a8cfd045600b84281b7aaf52b1159869ac645a63801` includes the [field quantities and descriptions](stack-digits.md), both Page labels and the eight new [item panels](item-attack.md). It uses the provisional Inventory heading. A subsequent party test found different enemy movement after using items. The ordinary opening replays and the assisted Gwayne encounter below did not expose this difference.

[Follow-up gallery](../work/item-forest/index.html) · [Findings and reproduction](item-forest.md) · [Pine control](pine.md). Six of the eight longer tests changed enemy movement after the menu closed. Five produced different subsequent encounters. The original Japanese game also changed the later encounter with a one-frame input delay.

## Which calls changed

The first combination, `7b6ba2f7`, put two extra calls on the shared action path. In a controller replay Julian’s clock disagreed for one frame at 16,602. On Khalid’s route both the clock and the random sequence changed at 14,862. Restoring the original two action calls fixed the ordinary forest routes, and restoring just the three command calls did not. Even a short test at the shared action entry could disturb one or both routes.

The second attempt copied the action prefix to 5E:6003, returned to C2:CC7C and kept C2:CC41–CC7B unchanged. Tracing Quality Balm revealed that rerouting just C2:CBC7 left the original four-cell action box. The tested party actions reached C2:CBF2 and called the item resolver from C2:CC3E. The [additional branch](../asm/item_route.asm) now checks the return address at C2:065B and runs a copy of the original multiplication before entering the item prefix. The builder checks each copied instruction and preserves the original source records. The Lua probes report the equivalent original instruction addresses for the relocated calls.

## Measured results

* The checker first reproduces both failures on the original combination. With the item dispatch in place, 40,180 recorded frames and all 12 screenshots matched Elm from B49 through camp, allowing for the relocated dialogue cursors. The 16 Julian and six Khalid supply changes occurred at the expected times.
* Against Gwayne, 988 data files match the standalone trials. These include the input and combat traces and the captured graphics buffers. Of 33 selected panels, 31 have identical screenshots. The two other captures have a moving background behind the second command. The checker compares the actual foreground and outline in all three attack-item cases.
* The joined field checks cover 24 shop and return frames, 13 assisted bags, 60 equipment and inventory panels and nine item-use captures. The monitor checks the same transfer lines as the Panacea repair.
* The keyboard checks cover 440 empty-name and return samples on eight heroes and 222 fast-edit samples on Julian and Katarina. Three emulator cores passed twelve cold boots, nine writes, 27 reloads, six multi-file restarts and six imported names. The text routing checks cover 3,072 event lookups and 473,605 cursor positions.
* In a separate forest battle, the party used one of the eight items and then checked Equipment and Inventory before returning to the field. Further idle time exposed different movement on six of the eight schedules. On Supreme Balm the next encounter began 416 frames earlier. Depetrifier returned from combat one frame earlier. This remains an open timing issue. No game code sets the random sequence to an expected value.

Recheck with `python3 -B -m tools.cypress --recheck work/cypress/fixed`. For a fresh matrix, use `--capture` with an unused path. These commands rebuild from the project inputs and use the earlier retained controls. The additional roaming-enemy study is separate.
