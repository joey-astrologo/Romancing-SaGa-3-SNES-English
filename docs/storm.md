# Ellen’s two-page storm speech

The opening cartridge now draws Julian’s first sentence and Ellen’s two English pages in [event 846](opening.md). After the first confirmation, the lower window reopens with Ellen’s second sentence. After the next confirmation, Sarah’s Japanese question appears above it. Ellen’s second page stays visible. Five of the original seven speech windows still use Japanese in this build. The [next cartridge](name-window.md) adds the fifth speech with Sarah’s live name.

## Inspect the result

```sh
python3 -m tools.build
python3 -m tools.regression --storm --jobs 6
```

Pass the printed run directory to `python3 -m tools.gallery` and open `work/screenshots.html`. The five comparisons at the top include both pages, the two speakers together, the Japanese original, the player name and a delayed confirmation. The [full regression command](regression.md#run-locally) adds the other experiments.

The runner creates the test image privately and removes each temporary ROM. The [first-line cartridge](first-line.md) remains the reference for this experiment. The [room cartridge](english-cartridge.md) is still separate. Only Mesen has run the storm build.

## Page layout

The [remaster match](opening-layout.md) at line 59200 contains an extra pause and a newline between two sentences. The Japanese SFC speech occupies 24 bytes from file offset `3C1484` through `3C149B`. Each of the three rows has room for 144 pixels. The second English sentence uses all three.

| Program part | CPU start | Bytes | Layout |
|---|---|---:|---|
| Ellen’s first page | `FC:E16E` | 43 | 131 pixels, nine blocks, pause at `FC:E198` |
| Close and reopen | `FC:E199` | 9 | Close, restore the original window position and redraw its speech tail |
| Ellen’s second page | `FC:E1A2` | 89 | 97, 84 and 87 pixels, seven, six and six blocks, pause at `FC:E1FA` |
| Return to the original script | `FC:E1FB` | — | Select Sarah as the next speaker |

Two Mesen experiments tested the transition. Three newline commands scrolled each new row up from the bottom. Closing and reopening used the original window commands, restarted the allocator at the first block and drew the new rows from the top. The [builder](../tools/storm.py) uses the second approach. Both sentences use the game’s existing pause command. The player decides when to advance.

The 141-byte speech adds 117 bytes to the first-line build. Including Julian’s extra 35 bytes, the relocated event occupies 611 bytes from `FC:E060` through `FC:E2C2`. The subsequent name command is at `FC:E268`. Its work RAM buffer still begins at `7E:D56D`, and the jump at `FC:E2C0` still targets event `848`.

## Cartridge audit

The two English windows need 26 distinct letters, spaces and punctuation marks. That set would exceed the available mask space after the existing width table in FA. The [renderer](../asm/room.asm) keeps Julian’s indices, adds the new characters and reads the larger mask table from FC. It checks the bank, event ID and both speech ranges before handling a Latin block. All later Japanese text uses the original rendering code.

| File offset | Span in bytes | Contents |
|---|---:|---|
| `001B86` | 4 | Event selector call |
| `00FFDC` | 4 | Complement `5D5A` and checksum `A2A5` |
| `3A58E0` | 223 | Drawing routine |
| `3A59E0` | 26 | Character advances |
| `3CE030` | 34 | Selector extension |
| `3CE060` | 611 | Opening script |
| `3CE400` | 1,664 | Foreground and outline masks |
| `3F1FF7` | 5 | Font hook |

Exactly 2,554 bytes change. All 3,072 stock event ranges and their contents remain intact. The eight spans can be restored to reproduce the verified source image. The candidate storage is only tested on these routes.

## Confirmation and story timing

Frames come from the replay input schedule. A normal run spends 60 additional frames in the scene. The delayed run leaves the first page up for another 60 frames. There is no automatic advance at either interval.

| Route | First pause | Press A | Second pause | Press A | Event 848 |
|---|---:|---:|---:|---:|---:|
| Julian, slower confirmations | 1455 | 1500 | 1530 | 1560 | 1882 |
| Julian, extra reading time | 1455 | 1560 | 1590 | 1620 | 1942 |
| Fixed name, Julian and Sarah tavern routes | 1425 | 1440 | 1470 | 1500 | 1732 |
| Renamed Sarah, Thomas and Ellen tavern routes | 1785 | 1800 | 1830 | 1860 | 2092 |

All subsequent commands in `846` must retain the same timing relative to the extra reading time. The tests check each frame, operand, name read and event transfer. Two other replays follow Mikhail through `845` and Khalid through `847` without any new page, input or timing shift.

Independent runs on the unmodified Japanese ROM waited 60 extra frames before dismissing Ellen’s single speech. They reproduced the two full name screenshots, including the 14 pixels of animated scenery at the far left. They also reproduced the four routes from event `848` through the tavern, including the following differences from the ordinary schedule.

- Julian and Sarah reached `849` and `84A` 62 frames later.
- Thomas and Ellen reached `849` 59 frames later and `84A` 60 frames later.
- The subsequent tavern dialogue and branches shifted by 60 frames on all four routes.

The checker uses those exact transition times. There is no general tolerance for a frame of drift.

## Visual evidence

The [read-only observer](../tests/mesen/first_line.lua) logs all 41 English block draws and their font width reads. It saves the lower panel seven frames after each of Ellen’s pauses and again seven frames after Sarah’s pause. The compiler and [unit tests](../tests/test_storm.py) check the two speech ranges, the page controls, the 26 glyph indices and the return to Japanese.

Each appearance of Ellen’s window must match the [preview](opening-layout.md) across all 144 × 48 pixels. The live tile map and patterns of the second page must remain identical while Sarah speaks. The Japanese reference checks Sarah’s upper window separately. See `storm` in `results.json`, `blocks.tsv`, `trace.tsv` and the `first/` subdirectory of each `mesen-storm-*` session.
