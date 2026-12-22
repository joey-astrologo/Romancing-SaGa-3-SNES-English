# Julian’s first English sentence on the cartridge

The game now draws the first English sentence of [event 846](opening.md) from a temporary cartridge. The two rows match the [layout preview](opening-layout.md) in all seven replays that enter the opening. The other six windows stay Japanese in this build. The [next experiment](storm.md) adds Ellen’s two-page speech. The test covers four possible protagonists, both sources for Sarah’s name and two routes through the adjacent events.

## Run and inspect

```sh
python3 -m tools.build
python3 -m tools.regression --first-line --jobs 5
```

Use the [regression setup](regression.md#run-locally) with WLA-DX and Mesen. This option includes the Japanese relocation and preview tests. Pass the printed directory to `python3 -m tools.gallery`, then open `work/screenshots.html`. The first five comparisons show the source and cartridge, the preview and cartridge, Ellen’s reply, the eight-character name and the final window. The gallery and the run directory contain game assets and stay private.

Each `mesen-first-*` session uses its own temporary image. The runner checks its hash before discarding it. The opening cartridge and the [English room cartridge](english-cartridge.md) are independent experiments. They currently use the same space in bank FA and the same two hooks. A combined build will need a shared selector, renderer and font allocation.

## Where the sentence comes from

The [builder](../tools/opening_english.py) starts with a byte-identical Japanese image. The layout study checks the first speech against remaster line 59172 using both its decoded Japanese and its original location. The two English rows each measure 73 pixels including the outline. The builder compiles only the 14 distinct characters in those rows.

The Japanese speech occupies 17 bytes, including a line break and pause. In the relocated script, the English version occupies 52 bytes. The rest of the opening keeps all 442 Japanese bytes. The six later speech records and the commands after the first window move forward by 35 bytes. The name command now starts at `FC:E1F3`, still uses `7E:D56D` for the substituted text and resumes at `FC:E1F5`. The final jump at `FC:E24B` still targets event `848`.

| File offset | Span in bytes | Contents |
|---|---:|---|
| `001B86` | 4 | Long call after the original event lookup |
| `00FFDC` | 4 | Complement `6A13` and checksum `95EC` |
| `3A58E0` | 213 | Latin drawing routine |
| `3A59E0` | 14 | Character advances |
| `3A5A00` | 896 | Foreground and outline masks |
| `3CE030` | 34 | Selector override for `846` |
| `3CE060` | 494 | Opening program, ending before `3CE24E` |
| `3F1FF7` | 5 | Jump from the font routine |

The audit checks all eight spans and all gaps. Exactly 1,657 bytes differ from the verified Japanese source. All 3,072 original event boundaries and payloads remain intact.

## Keeping the first pause on time

The [65816 code](../asm/room.asm) takes the Latin path only in bank FC, in event `846`, with the script cursor immediately after a marker in the first speech. Other calls use the Japanese renderer. The ordinary game code allocates and transfers the tiles.

Each row has five 16-pixel blocks of lettering. An initial experiment with the ten blocks, one newline and one pause reached the pause on frame 1285. Japanese reaches it on frame 1288. Three additional empty blocks at the end of the second row restore those three frames without changing any visible pixels. The first row uses five slots, the second uses eight, and both fit within the nine available slots.

| Replay | Pause | Window closes | Event 848 |
|---|---:|---:|---:|
| Julian with slower confirmations | 1288 | 1322 | 1822 |
| Fixed name, Julian and Sarah tavern routes | 1288 | 1292 | 1672 |
| Renamed Sarah, Thomas and Ellen tavern routes | 1619 | 1652 | 2032 |

The checker validates the exact marker, address and frame of each English dispatch against the compiled program and the corresponding Japanese time slot. It accounts for the new addresses of subsequent commands and compares the original sequence, arguments, work RAM reads and frame numbers. It also replays Mikhail through `845` and Khalid through `847`. Both must avoid English drawing entirely. See the [relocation tests](opening-relocation.md) for their routes.

## Independent visual evidence

The [observer](../tests/mesen/first_line.lua) reads the live window geometry, block positions and font table accesses. It captures all 108 map entries and the associated 2bpp patterns three frames after the pause starts. It also takes a screenshot. It never writes video memory. The runner rejects preview data in cartridge sessions.

- `blocks.tsv` must match the script cursors, marker bytes, map positions and width reads of all 13 blocks.
- `first/tiles.bin` must match the independently composed foreground, outline and background on all three rows, including blank space.
- `first/page.png` must match the reviewed ink mask and every RGB pixel in the preview’s 144 × 48 text area. Julian’s normal frame 1300 capture also uses a separate reference covering the border and speech tail.
- `results.json` records the byte audit and paired trace lengths under `first_line`. The seven opening replays also report the first pause and transfer frames.

The [unit tests](../tests/test_opening_english.py) restore the exact source bytes, decode the compiled mask data and reject changed dispatches, timing, name pointers and tile data. A separate negative Mesen run flipped one bit in the punctuation mask with a valid cartridge checksum. The graphics check rejected the ninth tile on the second row.

This pilot tests Mesen. The three-core room and save checks still exercise Katarina’s separate cartridge. Hardware, a combined build, the other English windows and extra confirmations remain open.
