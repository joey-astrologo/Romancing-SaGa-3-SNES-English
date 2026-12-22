# English opening on four emulators

This test follows Julian with Sarah’s default name and Sarah with an eight-character custom name. Each replay starts at power-on, goes through all nine English pages of [event 846](finale.md) and continues until clouds appear in event `848`. The name screen still uses the Japanese keyboard. The [combined build](combined.md) repeats these checks alongside the [English room](english-cores.md) and [save tests](savegame.md) on one cartridge.

## Run the tests

Follow the [local setup](regression.md#run-locally), then run

```sh
python3 -m tools.build
python3 -m tools.regression --finale --cores --jobs 6
```

Pass the directory on the first line to `python3 -m tools.gallery`. The first two sections in `work/screenshots.html` start on page 7. Compare the default name on Julian’s route with the eight characters on Sarah’s. On both routes Thomas’s upper window stays open. Select **Next scene** to check that the fade finishes.

The [worker](../tools/core_boot.py) starts each libretro core in a fresh process with a private copy of the opening cartridge and 8 KiB of FF SRAM. It sends the same controller sequence as the [Mesen test](../tests/mesen/opening.lua), including single presses to advance Ellen’s second pages. No libretro session uses a savestate or writes to work RAM. Standard bsnes uses a private SRAM file. Accuracy and Snes9x read back the SRAM buffer before play starts.

## What each screenshot proves

Each core compares ten full screens per route to [fixed Mesen references](../tests/mesen/core-opening.json). The [color conversion](../tools/core_room.py) reverses the bsnes color curve and checks both copies of each doubled column on Accuracy. All 256 × 224 pixels are compared as five-bit RGB channels, including the upper and lower windows and the speech tails. There is no cropping, masking or search for a nearby matching frame. The gallery keeps the original PNGs.

| Page | Julian pause | Core capture | Sarah pause | Core capture |
|---|---:|---:|---:|---:|
| 1 · Julian | 1288 | 1288 | 1619 | 1619 |
| 2 · Ellen | 1455 | 1462 | 1785 | 1787 |
| 3 · Storm | 1530 | 1537 | 1830 | 1836 |
| 4 · Sarah above Ellen | 1589 | 1596 | 1889 | 1894 |
| 5 · Thomas | 1662 | 1666 | 1962 | 1965 |
| 6 · Before the name | 1704 | 1708 | 2004 | 2007 |
| 7 · With the name | 1760 | 1767 | 2036 | 2042 |
| 8 · Laughter | 1826 | 1830 | 2096 | 2098 |
| 9 · Rain | 1887 | 1890 | 2127 | 2127 |
| Transfer to 848 and clouds 200 frames later | 1942 | 2142 | 2152 | 2352 |

The pause columns use Mesen’s script dispatch frames. To select fixed video capture times, we compared adjacent frames on all three cores with the reviewed Mesen pictures. The short pauses on Sarah’s route leave fewer choices. The three cores use one schedule per route. The reference images come from the nine `first/` page captures and the Mesen clouds capture. To reproduce their normalized hashes, call `core_room.fingerprints(folder / "first", "mesen", core_opening.SHOTS)` on a reviewed Mesen run. The light at the far left can change between Mesen runs. The live Mesen replays independently check the text, tile patterns, commands, pause frames and the full clouds image.

## Timing and names

[The checker](../tools/core_opening.py) requires both Mesen routes and all six libretro runs with the same cartridge and SRAM digests. Both Mesen handoff frames and all 18 pause frames must match the schedule. The runner records the six cases under `finale.cores` in `results.json`. Each case has a `core.json` with its version, capture times and work RAM samples.

Accuracy and Snes9x each supply 17 samples on Julian’s route and 23 on Sarah’s. Each sample checks the event, script pointer, script end, active flag, protagonist and eight bytes of the name buffer.

- At the nine pauses the script pointer must identify the matching pause command in bank FC. The first appearance of a pointer in a frame-end sample can precede its dispatch. These checks verify the pointer at each scheduled pause.
- The name command at `FC:E336` calls a temporary script in work RAM on frame 1749 or 2019. Every pointer from `7E:D56D` through the exclusive end (`D56F` or `D575`) is checked. Both routes must restore `FC:E338` and the script end `E3F1`.
- The frame before the transfer must still show `846` at `FC:E3EE`. On frame 1942 or 2152 the game must enter `848` at `FC:1836` with end `1867`. The clouds capture checks `FC:183E` after the fade.

Standard bsnes 115 exposes no work RAM through this interface. Its evidence is the ten images per route, including the first visible scene after the transition. The tests do not establish exact internal timing on bsnes or compatibility with physical hardware.

## Checking the checker

The [unit tests](../tests/test_core_opening.py) cover the input schedule, capture inventory, state changes and missing emulator pairs. A separate fault test cleared bit `40` at file offset `3CEBCB` in a private copy and updated the checksum. Each core rejected just the laughter image. The only changed pixel was at (117, 153) in the normalized frame, on the capital H. The original image and references stayed unchanged.
