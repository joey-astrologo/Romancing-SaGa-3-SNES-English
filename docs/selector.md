# A lookup table for translated events

The [playable pilot](playtest.md) checks two event numbers directly in code. That routine has only five bytes left before the room script. The experimental build keeps those two English scripts, the font and the renderer exactly where they are. It looks up each event in a sorted table. Adding another destination costs seven bytes in the table and leaves the search routine the same size.

## Run the trial

Follow the [local setup](regression.md#run-locally) and run

```sh
python3 -m tools.build
python3 -m tools.regression --directory --saves --jobs 8
```

Use `--directory` alone for the Mesen checks. Adding `--cores` includes three libretro cores. Adding `--saves` includes those cores and the slot-one checks. The [font placement experiment](storage.md) runs on its own temporary image when `--storage` is also supplied. Use `--integrated` to run [both changes on one cartridge](integrated.md). These tests leave the exported SFC and IPS alone.

## How it works

The game derives the start of one script from the end of the preceding script. A change to the original pointer table could therefore affect a neighboring event. The [assembler routine](../asm/selector.asm) intercepts the lookup at `C0:1B86`, after the game has calculated the original pointers. It stores the original end and searches for the 16-bit ID in `$8D`. Missing IDs keep the original result, including zero-length events.

The [builder](../tools/selector.py) sorts the rows, rejects duplicate and out-of-range IDs, and requires a nonempty script with its start and exclusive end in the same bank. Fields are little-endian. Event IDs and CPU addresses below are hexadecimal.

| ID | Start | Exclusive end | Row bytes |
|---|---|---|---|
| `401` | `FA:5840` | `FA:58D7` | `01 04 40 58 FA D7 58` |
| `846` | `FC:E060` | `FC:E3F1` | `46 08 60 E0 FC F1 E3` |

The 84-byte routine at `FA:58E0` uses a binary search. It keeps the lower and exclusive upper row numbers on the stack, computes seven times the midpoint for each comparison and only reads the destination on a hit. It restores X, the accumulator and flags, then executes the displaced accumulator width change before returning to `C0:1B8A`. The routine uses no new persistent RAM or save data.

The table starts at `FA:5E20` and occupies 14 bytes. The measured padding ends just before `FA:6000`, allowing at most 68 rows at this address. A larger table needs a different placement. The trial checksum is `CC24`. The SHA-256 is `cc4c7194048812a4461fb8e40ea1240e07e0f4ee14c7a158cbe5380ce40bceb1`.

## Exhaustive CPU checks

The [probe](../tools/selector_probe.py) temporarily redirects reset, initializes the CPU and loops over the original game routine at `C0:1B4C`. Each iteration stops short of running the event body. The [Mesen observer](../tests/mesen/selector.lua) checks the event ID, processor status, accumulator, X, Y, stack pointer, direct page and banks around the call. Python compares the returned start, bank and end against the Japanese pointer tables and the requested overrides. Every ID from `000` through `BFF` must appear once, in order.

| Directory | IDs checked | Overrides | Original destinations | Maximum comparisons |
|---|---:|---:|---:|---:|
| Two playable scenes | 3,072 | 2 | 3,070 | 2 |
| Synthetic sample | 3,072 | 593 | 2,479 | 10 |

The second fixture uses 593 evenly spaced IDs including both endpoints. Its 4,151-byte table at `ED:6000` has distinct dummy destinations. This tests the search at the scale of the [storage estimate](storage.md). It does not establish that the region can be used throughout the game, that those scripts fit, or that their text has been translated.

In the private run folder, `selector-pilot/lookups.tsv` and `selector-stress/lookups.tsv` record ID, bank, start, end and comparison count. The two sweeps are recorded separately under `directory.sweeps` in `results.json`. The [unit tests](../tests/test_selector.py) cover row encoding, placement limits, corruption, fixture isolation and save routes. Separate fault injections changed the end of `401`, the bank of `846` and the return carry flag. The probe rejected each change.

## Gameplay checks

The unmodified trial image runs the same inputs as the [combined pilot](combined.md). The 15 Mesen pairs check event timing, letter reads, rendered tiles and name handling. The 24 libretro pairs cover startup, both name paths and both choices across three cores. The three new writers and 27 reloads include transfers to and from the Japanese game across all core combinations and to and from the playable build on each core. Only the first save slot after Continue preparations is covered. These replays and the two CPU sweeps serve different purposes. An exhaustive pointer check does not play every scene.
