# Katarina’s first save and reload

Katarina can save in Monika’s room as soon as she chooses **Continue preparations**. The test saves immediately there. It uses the normal game menu and a fresh copy of the cartridge for every restart. A Japanese save loads on the [English room pilot](english-cartridge.md) and reaches the translated question when Katarina walks out and returns.

## Reproduce it

Follow the [regression setup](regression.md#run-locally) and run from the project root.

```sh
python3 -m tools.build
python3 -m tools.regression --saves --jobs 6
```

This includes the Japanese baseline and the English core tests. Pass the printed run folder to `python3 -m tools.gallery` and open `work/screenshots.html`. The first section follows a single Japanese save on Snes9x. **Reopened choice** compares two restarts using that same file. The Save and Load screens are still Japanese.

## Coverage

The [runner](../tools/savegame.py) creates a Japanese and an English save independently on each of bsnes, bsnes2014 Accuracy and Snes9x. Each writer starts from power-on with 8 KiB of FF bytes and chooses Prepare. It stores the resulting SRAM privately under its run folder. The emulator exits before any load session starts.

| Save source | Readers per source core | Restarts across three source cores |
|---|---|---:|
| Japanese | Japanese build on the same core | 3 |
| Japanese | English build on each of the three cores | 9 |
| English | English build on the same core | 3 |
| English | Japanese build on the same core | 3 |

The six writers and 18 readers run as separate processes with fresh temporary home directories. Each reader receives a new temporary ROM and only the specified writer’s 8 KiB of SRAM for its game state. No savestate, map warp, story flag edit or text injection is involved. Snes9x and Accuracy expose a save buffer that the frontend reads and writes. Standard bsnes manages its own file beside the private cartridge. The worker reads the file after unloading the core.

## Controller route and evidence

The [controller driver](../tools/core_boot.py) holds each menu button for four frames. The game presents the current slot with Katarina’s name, 145 HP, 10 LP and the location ロアーヌ侯宮. The first slot is initially unused.

| Session | Frame | Action or checkpoint |
|---|---:|---|
| Save | 9415 | Capture the room after Prepare |
| Save | 9470, 9600 | Press Select to open the menu and Up to wrap to セーブ |
| Save | 9625, 9650 | Capture the selected command and press A |
| Save | 9740, 9770 | Capture the three empty slots and confirm slot one with A |
| Save | 9850, 9980 | Capture the confirmation and finish the session |
| Load | 120–270 | Press Start every 30 frames to reach the Load screen |
| Load | 295, 330 | Capture the occupied slot and confirm it with A |
| Load | 680 | Capture the restored room before movement |
| Load | 720–759 | Walk Down into the hall |
| Load | 810–1470 | Press A every 30 frames through the chancellor interaction in event `400` |
| Load | 1450, 1500–1539 | Capture the hall, then walk Up into the room |
| Load | 1670, 1680, 1755 | Capture the question, press A and capture both choices |

Every case checks [whole-screen RGB hashes](../tests/mesen/savegame.json) at the core’s original resolution. The room before saving and the room after loading use identical hashes within each core. The two final screens use the **reader’s** language. The same Japanese save must show Japanese on the original cartridge and English on the temporary build.

On Snes9x and Accuracy, work RAM observations check protagonist 7 at `F000`, the eight name bytes at `F300`, HP at `F014`, actor flag C at `F485` and story flag 2 at `F4AA`. The flag checks use the low nibble. The writer checks the completed Prepare branch twice. The reader checks the restored idle state, completed event `400`, the pause in `401` and the two-option menu. The final script pointer must be `FB:08F3` on Japanese or `FA:58D0` on English. Standard bsnes provides file and screen evidence only.

## Two legitimate save images

Snes9x and bsnes produced the same 8 KiB file on both builds in the initial probes. Accuracy produced an additional Japanese file. Six bytes differed at offsets `0003`, `07B7`, `07CD`, `07E5`, `07FD` and `0815`. Moving only the Select press from 9470 to 9471 on the unmodified Japanese Snes9x replay reproduced the second file byte for byte. This demonstrates timing sensitivity. The meaning of each changing field remains unconfirmed.

The suite pins the two complete file hashes from Japanese runs. Accuracy may produce either file. The other two writers must match their original Japanese file. No SRAM fields are ignored. On cores exposing the buffer, all bytes must still be FF on frame 9740 and match the final file by 9850. Each restart must finish with every byte unchanged.

## Inspect a run

In `results.json`, `saves.writes` and `saves.reads` list all cases. Each reader’s `source` identifies its writer. Compare that writer’s `final.srm` with the reader’s `initial.srm` and `final.srm`. Each folder also contains `core.json`, `observed.json`, the PNGs and the worker log. Keep these local files private.

The [combined cartridge](combined.md) adds a third build. Use `--combined --saves` to add three new writers and 27 readers. Nine test Japanese to combined, nine test the reverse, and three on each core check combined to combined and both directions between the room and combined builds. The totals are nine saves and 45 restarts. The same screenshot, state and SRAM references apply to both English builds.

This covers one protagonist, one location and slot one. Overwriting a populated slot, other slots, later progression and hardware persistence need separate checks.
