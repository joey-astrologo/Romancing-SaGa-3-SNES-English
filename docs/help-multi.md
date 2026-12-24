# Native help in Skills and Spells

[Compare the six descriptions](../work/help-multi/paired/index.html) · [Review the measured transfers](../work/help-multi/paired/report.json) · [First Grand Slam proof](help-cart.md)

This private cartridge experiment uses two seconds per page, or 120 visible frames. The game draws the complete Steam text, including its targeting information. It needs no new button. The [Mesen observer](../tests/mesen/help_multi.lua) supplies assisted loadouts and normal controller inputs. It never writes lettering. The published build remains unchanged.

## Coverage

| Menu | Ability | Steam row | Native cells per line | Pages |
| --- | --- | --- | --- | --- |
| Spells | Lunar Light | skill_help:209 | 10, 10 | 2 |
| Spells | Ray of Hope | skill_help:204 | 10, 10 | 2 |
| Spells | Parhelion | skill_help:205 | 12, 9 | 1 |
| Skills | Grand Slam | skill_help:83 | 11, 11 | 2 |
| Skills | Nutcracker | skill_help:84 | 11, 9 | 2 |
| Skills | Aim | skill_help:114 | 13, 11 | 1 |

Each menu has three paired runs. The ordinary order demonstrates paging, rapid cursor moves and a one-page description held for 299 frames. Reversing the first two slots gives the second entry its own uninterrupted read. The third scenario presses Down at expiry. Each scenario also hides the panel after 91 visible frames, resumes on frame 92, switches actors and backs out to the main menu.

Lunar Light starts at frame 13692 and turns at 13812. Grand Slam starts at 13713 and turns at 13833. In the collision cases the hardware input latch cancels a staged transfer at 14291 in Spells and 14312 in Skills. The next ability appears at 14293 and 14314 respectively, on the same ticks as the controls. Thomas to Sarah in Spells and Khalid to Thomas in Skills both restart the same ability on page one.

The [verifier](../tools/help_multi.py) compares separate cold boots through frame 13310. Six paired replays cover 12,066 frames, 501 screenshot pairs, 41 native turns and two canceled transfers. Selection and draw events, cursor, 384 bytes of actor data per frame, sprite memory, help maps and background planes must match. It checks each page against complete source masks and the screenshots against their exact ink. The PNG API can sample adjacent walking poses. Only that area is exempt from the surrounding-pixel check, with sprite memory still compared every frame.

## Memory and limitations

The [assembly](../asm/help_multi.asm) uses 975 bytes at 45:6000, a 96-byte lookup table at 45:6600 and 13,376 bytes of pre-rendered pages at 46:0000. The builder checks the original mirrors in the aligned expanded Rowan image, seven hook sites, both checksum fields and the final SHA-256 `23b4e1756f7c1e86a67a66678c693c9cd54742643796134a571db8afe21a16e7`.

- The first experiment's two-byte clock at 7E:3D8C overlaps the actor picker’s graphics work. The new three-byte record at 7E:3D97–3D99 holds a marker, actor and entry, and page and count. An early trial relied on the emulator's uninitialized memory pattern. The tested cartridge explicitly initializes this record on entering the main menu and clears it when backing out of the actor picker. The observer checks every recorded access from the checkpoint. No control accesses or foreign trial accesses were observed.
- From 13620 through 15630 the secondary queue uses 7E:372C–3CAB. Only the expected block move and native DMA accessed that area in the trial, with zero accesses in the controls. Each upload is 1,280 or 1,408 bytes. The two canceled pages account for the extra 2,688 staging writes. The area has other uses before the measured window.
- The idle hooks compensate for the measured redraw latency. Held inputs, spell targeting, skill rearrangement, battles, other memory users, other emulators and real hardware still need validation. The evidence covers these assisted routes only. A larger set needs a storage plan, particularly for descriptions with one native row.

Recheck local recordings with `python3 -B -m tools.help_multi`. Add `--capture --output work/help-multi/rerun` for fresh, sequential recordings. Run `python3 -B -m unittest tests.test_help_multi` for the focused tests.
