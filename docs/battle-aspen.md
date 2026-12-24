# Victory and formation checks

[Open the comparison](../work/aspen-preview.html#hp) · [Replay driver](../tools/aspen_cases.py) · [RAM setups](../tests/mesen/aspen_cases.lua) · [Currency](reward-aspen.md)

## HP Increased!

The Japanese HP line and Steam system 325 agree. Aspen draws **HP Increased!** in the solo victory bubble. This is a separate message from the WP and MP increases. The [hook](../asm/aspen_hp.asm) at C2:CD9E calls the original renderer, checks the source at FD:9A5E, position 0D15 and width 8, and updates only the measured bubble. The [builder](../tools/aspen_hp.py) reuses the WP lettering. Two tiles in each row change to produce the initial H. The new graphics occupy 64 bytes at EF:DFC0. Other layouts need separate captures.

The assisted Gwayne replay normally starts the award calculation with 999 HP and produces a WP increase. The [checkpoint](../tests/mesen/aspen_checkpoint.lua) is taken at frame 11000 on Birch. For the HP case the test sets current HP, maximum HP and the battle maximum to 992 before the calculation. The game raises the battle maximum to 993 and copies it back to the character. It enters the second draw at 11184 and returns at 11185. The verifier compares the full 1,024-byte buffer, 349 foreground pixels and the surrounding scene at frame 11192. The replay captures two preceding frames so that the displayed image has time to update. From 11190 through 11194 the test checks all sprite and video memory, including the top row clearing on 11194. The [before](../work/aspen3/cases/control/hp/11192.png) and [after](../work/aspen3/cases/trial/hp/11192.png) captures show the same increase.

## Can Katarina take the drop?

These are independent test setups in emulator RAM. Both cartridges start each comparison from the same checkpoint. The script changes the inputs and lets the SFC game decide whether to award an item. Each run compares the recorded calls, timing and the complete 1,130-byte party and inventory snapshot through frame 11250. It also checks every byte from F32A to F469 against the expected inventory change.

| Setup | Expected result |
| --- | --- |
| Regular fight | Dragon Scale in slot 3 |
| Lower starting HP | HP increases, then Dragon Scale in slot 3 |
| Fish Scale candidate | Fish Scale in slot 3 |
| 31 occupied slots | Dragon Scale in slot 32 |
| 32 occupied slots | No drop check or item panel |
| 32 occupied slots including a Dragon Scale | No drop check, even with room in the stack |
| 98 Dragon Scales and an open slot | The stack reaches 99 |
| 99 Dragon Scales and an open slot | Four candidate checks, no award or item panel |

At C2:E09C, an occupied final slot skips the drop routine. The full-bag result is specific to this encounter. It does not establish how shops, chests or scripted rewards handle full inventories. For Fish Scale the test changes the candidate at C2:E0BE from DC to DB before the game checks and inserts the item. This confirms inventory insertion and the English message together. It does not establish a natural Fish Scale drop from Gwayne.

## Party positions

The second checkpoint starts at frame 9800 before Julian’s forest encounter. Desert Lance is the original arrangement. Four other runs set the formation byte at 7E:F322 before combat. All five use the same A-button schedule. The menu at 10680 must have five distinct sets of sprite positions.

| Formation | ID | Source of third action |
| --- | ---: | --- |
| Desert Lance | 10 | FD:2CD4 at 11323 |
| Wedge | 1 | FD:2CD4 at 11323 |
| Whirlwind | 2 | FD:2860 at 11324 |
| Rising Phoenix | 3 | FD:2CD4 at 11323 |
| Genbu Stance | 4 | FD:2860 at 11324 |

Across the five pairs, the verifier compares full video RAM and all 544 sprite bytes at frames 10560, 10680, 10980 and 11340. It checks the three action calls in each run and the final state at 11420. The two different third turns are expected. No new action hooks ship in this batch. Remaining Japanese attack panels still need their own width and position tests.
