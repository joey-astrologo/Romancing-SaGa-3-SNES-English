# Font placement and script storage

The [playable build](playtest.md) keeps the layout tested in the [combined pilot](combined.md). It has 15 spare bytes after the opening and two spare glyph slots. This experiment moves the font data and drawing code in a temporary image. Both scripts, the selector, the name bitmap and all letter widths stay at their original pilot addresses.

## Reproduce the audit

Use the [regression setup](regression.md#run-locally), then run

```sh
python3 -m tools.build
python3 -m tools.storage
python3 -m tools.regression --storage --saves --references --font --relocation --battle --jobs 8
```

The [inventory](../tools/storage.py) writes `work/storage-plan.json`. Its offsets are hexadecimal file positions with exclusive ends. The regression report records the experimental cartridge under `storage`, paired replays under `storage.pairs`, and additional saves under `saves.storage`. These commands leave `build/latest-build` alone.

## What a larger sample would cost

The analysis uses the [existing feasibility screen](feasibility.md). It accepts unique, nonoverlapping matches with printable English and recognized commands, including passages that still need reflow. Of 547 unflagged passages with nearby support, 536 have a modeled byte count. The second row includes the first. Neither is a count of approved translations.

| Sample | Passages | Events | Japanese text bytes | English text estimate | Whole event copies | Directory | Font slots |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nearby support | 536 | 181 | 8,646 | 19,855 | 56,975 | 1,267 | 69 |
| All modeled hits | 1,098 | 593 | 22,064 | 51,065 | 102,868 | 4,151 | 76 |

For each event, count the original bytes once, subtract each matched Japanese span and add the estimated English bytes. This preserves the cost of all other instructions and text in a relocated copy. The model uses one byte per printable character, one per newline or pause and two per stored name command. The actual renderer adds block markers, duplicated letters at boundaries, pauses and page controls. The estimate excludes compression, extra layout changes and script-specific fixes. It cannot predict the final ROM size.

The current 59-byte selector leaves five bytes before the room. A possible lookup table would need seven bytes per event for a two-byte ID, three-byte start and two-byte exclusive end, plus lookup code. The estimates include the table only. The trial still uses the two-event selector.

The broader sample needs 40 more printable symbols beyond the current 36. Seventy-six masks at 64 bytes each need 4,864 bytes, plus 77 bytes for widths and the renderer’s final word read. A reserved slot is space to draw a character later. The test still renders the same 36 glyphs. New punctuation, digits and letters need bitmap design, width checks and review in context.

## Candidate space

The scan splits at every 64 KiB boundary and records consecutive FF runs of at least 128 bytes. The original image contains 112 such runs totaling 183,216 bytes. The second scan excludes event tables and scripts, known fixed strings and description spans, the cartridge header, trial edits and room for all 128 glyphs and widths. Splitting at exclusions leaves 115 runs totaling 173,158 bytes. Some may be padding inside live data structures. No automatic insertion uses this list.

The simulation reserves both actual pilot scripts, removing their modeled copies from the remaining request. It places 591 other whole events and the proposed 593-entry directory, totaling 106,383 bytes. It places larger items first into the smallest remaining span that fits. It leaves the last byte of a bank unused if the exclusive end would wrap through zero.

| Minimum run | Candidate bytes | Runs used | Bytes left unplaced |
|---|---:|---:|---:|
| 4,096 | 88,328 | 12 | 18,065 |
| 2,048 | 114,196 | 21 | 0 |
| 1,024 | 144,711 | 38 | 0 |

These are packing simulations. A successful fit assumes every selected span can be overwritten. That assumption has not been established. Smaller spans can increase the number of runs used because the algorithm favors close fits. The largest remaining candidates begin at `04CF56`, `215841` and `2D5B8B`. They have not been cleared for use.

## The temporary relocation

The longest original FF run is `2DC3C0–2DFFFF`, 15,424 bytes. The trial reserves an aligned 8 KiB region inside it. The header and 4 MiB mapping stay intact. The [assembler](../asm/room.asm) receives new addresses for the renderer and mask reads.

| Item | Playable CPU address | Trial CPU address | Trial bytes |
|---|---|---|---:|
| Room | `FA:5840` | `FA:5840` | 151 |
| Opening | `FC:E060` | `FC:E060` | 913 |
| Widths | `FA:5A80` | `FA:5A80` | 36, with 129 reserved |
| Drawing code | `FA:5AC0` | `FA:5C80` | 385 |
| Letter masks | `FC:E400` | `ED:D000` | 2,304, with 8,192 reserved |

This leaves 2,447 consecutive FF bytes from `FC:E3F1` up to `FC:ED80`. Both images preserve all 3,072 original event ranges. The trial checksum is `E4CC` and its SHA-256 is `c744cbf24176b8630f3e72f6e3085be7123cf32cc07bf8cfd71d31349c88601a`.

## What the tests can establish

The [Mesen observer](../tests/mesen/opening.lua) watches CPU reads and execution in the old masks and proposed allocation, including mirrored banks. On the ordinary combined build it rejects reads in the new region. On the trial it rejects reads in the old region or outside the populated 36 masks. A glyph must consume 64 sequential bytes. The checker compares every mask index to the width reads and checks both runs against the same tile and screen references.

The suite runs the same 15 Mesen cases and, with `--cores`, 24 libretro cases as the combined cartridge. With `--saves`, it adds three writers and 27 restarts. Each core reads Japanese and trial saves in both directions across all writer and reader pairs. Local restarts also cover trial to trial, trial to playable and playable to trial. Only slot one after Continue preparations is covered.

In the paired Mesen runs, the two images produced identical event traces and read the same 3,546 masks each. Eight opening runs used 422 masks apiece, the two choice runs used 85 each and the five other runs used none. All 36 glyphs appeared. A separate test deliberately swapped the expected placements. The observer rejected the first letter on each image, at `ED:D080` on the trial and `FC:E480` on the playable build.

These checks cover specific routes. They cannot rule out other uses of bank ED by untested maps, graphics transfers or late events. The larger allocation remains experimental. The [event table trial](selector.md) tests the two existing events and all 3,072 lookups independently of the font relocation. The [integrated trial](integrated.md) exercises both changes together and includes a separate test for all 128 slots.
