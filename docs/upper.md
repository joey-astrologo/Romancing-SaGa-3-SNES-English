# Sarah’s question and Thomas’s reply

The [temporary opening cartridge](../tools/upper.py) now draws the first five of the seven speeches in [event 846](opening.md) in English. Sarah’s question appears above Ellen’s last sentence. Both windows close before Thomas answers. His reply stays on screen through both pages of the [sentence with Sarah’s name](name-window.md). Laughter and the final line about the rain remain in Japanese.

## View the result

```sh
python3 -m tools.build
python3 -m tools.regression --upper --jobs 6
```

Pass the printed run directory to `python3 -m tools.gallery`. Open `work/screenshots.html` and select the first section. **The exchange** shows the two new windows in order. **Sarah** and **Thomas** compare each speech with the earlier Japanese text. **Both pages** shows the lower window changing while Thomas’s reply stays visible. **Player name** compares the default and eight-character names.

This run includes all the [earlier opening tests](regression.md#run-locally). Only Mesen runs this cartridge. The room and save tests in the full suite use separate builds. The runner removes temporary ROMs and leaves the gallery and captures under `work/`.

## How the two windows fit

The [layout study](opening-layout.md) measured 144 × 48 usable pixels in each window. The game draws up to nine 16-pixel blocks per row. Both upper windows use the second dialogue window, at offset `40` in the game’s window state.

| Speaker | Remaster line | Japanese file offset | English CPU range | Row widths | First BG3 map word |
|---|---:|---|---|---|---|
| Sarah | 59209 | `3C14A7` | `FC:E206–E25B` | 135, 118 pixels | `2884` |
| Thomas | 59222 | `3C14DA` | `FC:E276–E2D6` | 90, 87, 107 pixels | `288C` |

Sarah’s first row takes all nine blocks. The game automatically advances to row two on the ninth draw. An early test also emitted a newline there. That skipped the second row, scrolled the first line away and delayed the pause by two frames. The [compiler](../tools/upper.py) now lets the game wrap at the right edge. After row two it emits one newline and four empty blocks to preserve the original timing. The three rows start at slots 20, 29 and 37. Ellen’s 19 blocks remain intact below.

Thomas’s text uses six, six and seven blocks. Two blank blocks on each of the first two rows and one on the last row bring all three rows to eight. The original window allocator places them at slots 0, 8 and 16. The lower window now starts at slot 25, one later than in the earlier name build. The end of the sentence starts at slot 27 for the default name and 33 for the eight-character name.

### Timing

Each Japanese dispatch in these two speeches has one English dispatch on the same frame. The 23 steps for Sarah and 27 for Thomas include the pauses. The game accepts the original inputs without adding a confirmation.

| Replay | Sarah’s pause | Thomas’s pause | Event 848 |
|---|---:|---:|---:|
| Julian | 1589 | 1662 | 1942 |
| Julian with extra time on Ellen’s earlier speech | 1649 | 1722 | 2002 |
| Fixed name, Julian and Sarah tavern routes | 1529 | 1602 | 1792 |
| Renamed Sarah, Thomas and Ellen tavern routes | 1889 | 1962 | 2152 |

The first lower name page originally used a screenshot three frames after the pause. In the new build that capture missed the last stroke of “called” even though the video memory snapshot was correct. The [observer](../tests/mesen/first_line.lua) now captures that page on both the name build and this build five frames after the pause, before the earliest replayed confirmation at six frames. The [timing checks](regression.md) also move the name-entry and renamed dialogue screenshots away from sprite and scenery transitions. The input schedule and full-screen reference hashes are unchanged.

## What the tests compare

- The [unit tests](../tests/test_upper.py) check both speech spans, the original script fragments between and after them, the automatic wrap and the exact mapping of commands to frames. A damaged upper tile or a snapshot from the wrong frame fails the retention check.
- Eight replays enter the scene. Each records 107 Latin block draws and their width reads in `blocks.tsv`. The observer saves the tile map and patterns for 108 tiles per window. The tests compare Sarah’s and Thomas’s upper panels with the English previews. They also compare each simultaneous lower panel with the corresponding image from the previous cartridge.
- The two snapshots of Thomas above the name pages must preserve all his tile map entries and patterns. The lower window still runs the original name command at `FC:E336`, reads the temporary name at `7E:D56D` and returns to `FC:E338`. The [reviewed captures](../tests/mesen/upper.json) include both complete name screens in the scene.
- All ten replays compare their complete traces to the previous cartridge. The four tavern routes must take the same branches. The two neighboring routes through `845` and `847` must match exactly without invoking the English renderer.
- In a separate fault check, clearing a single foreground bit of Sarah’s initial capital at file offset `3CEB8B` caused the first tile check to fail.

Look in `mesen-upper-*/first/` for the screenshots and memory snapshots, `name.tsv` for the live name source and saved cursor, `trace.tsv` for the command sequence and `upper` in `results.json` for timings and cartridge spans.

## Cartridge audit and space for the last two windows

Sarah’s speech grows from 25 to 86 bytes. Thomas’s grows from 31 to 97. The event grows by 127 bytes to 838, ending just before `FC:E3A6`. The last instruction at `FC:E3A3` still transfers to `848`. All 3,072 original event ranges and their contents are unchanged. The cartridge differs from the verified Japanese source in 3,347 bytes and has checksum `74A5`.

| File offset | Bytes | Contents |
|---|---:|---|
| `001B86` | 4 | Event selector hook |
| `00FFDC` | 4 | Checksum and complement |
| `3A5880` | 349 | Drawing routine with two additional speech ranges |
| `3A59E0` | 31 | Letter widths |
| `3A5A00` | 128 | Default name masks |
| `3CE030` | 34 | Event selector |
| `3CE060` | 838 | Expanded opening script |
| `3CE400` | 1,984 | Masks for 31 characters |
| `3F1FF7` | 5 | Font hook |

The script has 90 bytes left before the masks. The [renderer](../asm/room.asm) has only three bytes left before the width table, and the table has one byte left before the name masks. The two remaining lines bring the character set to 33. The [complete opening](finale.md) moves the width table, extends the renderer and verifies the timing of both final speeches.
