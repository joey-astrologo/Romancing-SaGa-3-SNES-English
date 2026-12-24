# Julian and Katarina on one cartridge

This page documents the two-event reference builds. The [current cartridge](ride.md) adds Monika’s ride and uses the relocated font and event table.

The [combined build](../tools/combined.py) draws [Julian’s opening](finale.md) and [Katarina’s choice](english-cartridge.md) in English. These scenes belong to different routes. Start a new game as Julian for the overlapping dialogue windows, Sarah for the player-entered name, or Katarina for the room choice. The translated scenes use the same event selector, font and drawing code.

The surrounding events, name entry keyboard, menus and save interface still use Japanese. This private pilot targets Japanese Rev 1. Hardware testing is still open.

## Play the pilot

The Bold version uses **D · Bold** at its original width. The first pilot remains the reference for the storage and event table experiments. Use [the playtest instructions](playtest.md) to start Julian’s route or to rebuild the local SFC and IPS files with `python3 -m tools.build --latest`. The [storage trial](storage.md) and [event table trial](selector.md) use separate temporary images. The [integrated trial](integrated.md) tests both changes on one image.

## Reproduce the checks

Use the [local setup](regression.md#run-locally) and run

```sh
python3 -m tools.build
python3 -m tools.regression --bold --saves --jobs 6
```

Use `--bold` alone for Mesen. It includes the original `--combined` reference. Adding `--cores` runs the three libretro cores. Adding `--saves` includes those cores and the slot-one save tests. The runner assembles the image from verified inputs, runs each case in a private directory and removes the temporary ROMs.

Pass the directory printed on the first line to `python3 -m tools.gallery`. Open `work/screenshots.html` and select **Both scenes**. The other tabs show Sarah’s two names, the transition to the clouds, Katarina’s choice and both outcomes, plus two nearby Japanese scenes. With save tests enabled, **Reopen the choice** shows the same save from the combined build loaded in Japanese and in English. Later sections retain the separate comparison builds.

## How the two scripts coexist

Both builds originally replaced the same instructions at `C0:1B86` and `FF:1FF7`. The opening’s renderer began at `FA:5880`, inside the room script. The room’s glyph data also occupied the location used by Sarah’s name. The combined build starts from the verified Japanese image and compiles both scripts together.

- The [selector](../tools/relocation.py) saves the result of the game’s ordinary event lookup. It tests the event number for `401` and `846`, substitutes the start, bank and exclusive end for a match, then restores the accumulator and flags. Other events keep their original pointers. Only five bytes remain before the room script.
- The [renderer](../asm/room.asm) now lives at `FA:5AC0`. Its room path checks bank FA and event `401`. Its opening path checks bank FC, event `846` and the translated speech ranges. The special case for Sarah’s default name still requires the expected caller, return address, name bytes and length. Other text uses the game’s original drawing code.
- The first 33 glyphs keep their opening indices. The room uses 23 glyphs, 20 of which are already present. Appending C, N and W gives 36 in total. The room compiler remaps its letters, leaving every block marker, instruction position and branch destination intact. In the original combined reference, the 913 opening bytes, default name masks and first 33 glyph masks match the separate opening build. Bold keeps these addresses and repacks the letter runs, widths, masks and default name. Individual draw markers may move within a line. Each command outside those runs stays in place.

## Byte audit

| File offset | Bytes | Contents |
|---|---:|---|
| `001B86` | 4 | Shared selector call |
| `00FFDC` | 4 | Checksum and complement |
| `3A5800` | 59 | Selector for both events |
| `3A5840` | 151 | English room through `FA:58D6` |
| `3A5A00` | 128 | Default name in two blocks |
| `3A5A80` | 36 | Letter widths |
| `3A5AC0` | 385 | Shared drawing code |
| `3CE060` | 913 | English opening through `FC:E3F0` |
| `3CE400` | 2,304 | Foreground and outline masks |
| `3F1FF7` | 5 | Shared font hook |

The two-event Bold cartridge differs from Japanese Rev 1 in 3,933 bytes and has checksum `59AA`. The original combined reference differs in 3,951 bytes and has checksum `E48F`. Both preserve the contents of all 3,072 stock event ranges and use the same ten edit spans.

There are 15 unused bytes between the opening and the glyph data. The masks end at `FC:ED00` exclusive. Only 128 consecutive FF bytes follow them, enough for two more masks at 64 bytes each. These measurements come from the current event banks. They do not establish that every unused-looking area elsewhere is safe.

## What must match

| Additional replays on the combined image | Sessions | Visual checks |
|---|---:|---:|
| Mesen opening, name paths, extra reading time, tavern and neighbors | 10 | 145 |
| Mesen room choices, two early exits and locked door | 5 | 9 |
| Four SRAM fills on each libretro core | 12 | 36 |
| Julian and renamed Sarah on each core | 6 | 60 |
| Wait and Prepare on each core | 6 | 18 |
| Save from the combined image on each core | 3 | 12 |
| Additional restarts involving the combined image | 27 | 135 |
| **Total added to the earlier suite** | **69** | **415** |

The table applies once to the original combined build and once to the Bold build. [Bold comparisons](regression.md#playable-bold-font) use the original combined image as the reference.

For the original combined build, the first 39 replays each have a corresponding separate build with the same input SRAM. The [runner](../tools/regression.py) applies the existing visual references to both runs. Mesen must match every traced event, command, argument and frame, along with tile captures and opening name and width reads. Room width reads are checked against the remapped indices. The two early exits and the locked door use isolated fixtures. Mikhail’s audience and Khalid’s route exercise the neighboring opening scripts through gameplay.

The libretro runs must match the separate runs’ capture inventories, normalized frame hashes, emulator versions and recorded states. Standard bsnes exposes no work RAM here. It supplies video evidence for both scenes and a private save file. The other two cores also verify the name reads, script return, event transfer, choices and story state. See [opening timing](opening-cores.md) and [room timing](english-cores.md).

The [save tests](savegame.md) use the game menu after Continue preparations. A combined save must load on the Japanese game across all nine writer and reader core combinations. Japanese saves must load on the combined build in the same nine combinations. On each core the suite also checks combined to combined, combined to room-only, and room-only to combined. Each of the 27 new restarts must leave the entire 8 KiB save unchanged.

Look under `combined`, `combined.pairs`, `saves.combined` and `cases` in `results.json`. The [unit tests](../tests/test_combined.py) check the byte audit, selector destinations, shared glyphs, placement failures, replay inventory and save routes. A separate negative test cleared bit `20` at offset `3CE557` in a temporary copy, removing one pixel from the lowercase e. Mesen rejected the first row in both scenes. The changed pixel appeared three times on Julian’s first page and once in Katarina’s question.
