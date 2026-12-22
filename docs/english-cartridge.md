# The first English cartridge test

Katarina’s choice in event `401` is the first scene that the temporary cartridge itself draws in English. It shows the official prompt before the pause and then both answers. The existing game code highlights the selected row and dispatches the result. Event `40D` and the rest of the game remain Japanese in this build. The [combined build](combined.md) adds Julian’s English opening.

## Reproduce it

Install Python 3.9 or newer, Pillow, Mesen and WLA-DX. Make `wla-65816` and `wlalink` available on the command path. This run used WLA W65816 10.7a and WLALINK 5.22a. The [input requirements](../DEVELOPMENT.md) cover the private Japanese Rev 1 and remaster files.

```sh
python3 -m tools.build
python3 -m tools.regression --english --jobs 3
```

Pass the run directory printed on the first line to `python3 -m tools.gallery` and open `work/screenshots.html`. Choose Prompt, Wait or Prepare at the top to compare the original and English cartridges. The two outcomes, two blocked paths and neighboring door are also available. The [full suite](regression.md#run-locally) can include the earlier relocation and font experiments alongside these tests.

The builder returns a 4 MiB in-memory image. Each English replay writes a temporary copy for Mesen and checks its hash before the temporary directory closes. The original files stay unchanged. The run retains screenshots, logs and state observations. No playable ROM or patch is exported.

## How the cartridge draws text

The [builder](../tools/cartridge.py) takes the decoded Japanese instructions and the local remaster strings from lines 62400, 62406 and 62408. It uses the [proportional alphabet](../tools/latin.py) to calculate the advance and two masks for each of 23 characters. A mask row occupies four bytes, two for the union of ink and outline followed by two for ink alone. Both words are little endian. The most significant bit represents the leftmost pixel.

Each English line contains eight 16-pixel blocks. The first byte of a block is `50` plus the number of pixels to clip from the first letter’s left side. Each following byte is `80` plus a character index. A character crossing a block boundary appears in both blocks with different starting positions. The next marker or control ends the run. This lets the game reveal text in blocks, with proportional spacing inside each block. It does not store a finished screenshot or a set of finished menu tiles.

The [65816 routine](../asm/room.asm) takes the English path only for event `401` in bank FA. It reads the character widths, shifts and merges the letter masks and supplies the two halves of the block at `7E:D33F` and `7E:D35F`. It uses the stock allocator at `FF:1F78` to advance beyond the first block of each line. The normal aligned drawing path at `FF:2067` then handles the background, transfer queue, cursor and option records. Other draws resume the Japanese routine at `FF:1FFC` after the displaced instructions.

This version is specific to this room. The compiler expects eight blocks on each of three lines. The source alphabet, negative offsets and line widths are checked at build time. Other text needs its own layout checks before using this path.

## Cartridge changes

File offsets are hexadecimal with no copier header. Sizes are the span lengths, including any bytes already equal to the new value.

| File offset | Bytes | Contents |
|---|---:|---|
| `001B86` | 4 | Call the event selector extension |
| `00FFDC` | 4 | SNES checksum and complement |
| `3A5800` | 34 | Redirect only event `401` |
| `3A5840` | 151 | English event, ending just before `3A58D7` |
| `3A58E0` | 201 | Letter drawing routine |
| `3A59E0` | 23 | Character advances |
| `3A5A00` | 1,472 | Character masks |
| `3F1FF7` | 5 | Jump to the drawing routine |

The image differs from the source in 1,874 bytes. Its SNES checksum is `B3D5`. The builder checks the source hash, measured space, boundaries, all changed and unchanged regions, checksum and all 3,072 original event ranges and payloads. A unit test restores the eight spans and compares all 4 MiB to the Japanese source.

The [earlier bank scan](relocation.md) found 2,089 consecutive FF bytes after the script pool in bank FA. The final mask ends at `3A5FC0` exclusive, just 64 bytes before the next data. The original script stays in place. This trial does not establish enough storage for a full alphabet or script.

## Timing and gameplay

The test uses the same controller schedule as the [Japanese replay](dialogue.md#the-choice-in-monikas-room). The English prompt finishes five frames sooner. Without a delay it consumed an earlier confirmation and selected Wait before the scheduled Down input. Adding the game’s `2B 01` wait before `2C` puts the pause back on frame 9152.

| Checkpoint | Japanese frame | English frame |
|---|---:|---:|
| First prompt glyph or block | 9139 | 9139 |
| Pause | 9152 | 9152 |
| Prompt capture | 9170 | 9170 |
| Resume after input | 9182 | 9182 |
| First option command | 9184 | 9184 |
| Second option command | 9195 | 9194 |
| Wait for selection | 9202 | 9203 |
| Options capture | 9260 | 9260 |
| Close | 9272 | 9272 |
| Dispatch selection | 9275 | 9275 |

The Japanese prompt uses two lines and scrolls when the second option appears. The English prompt takes one line. Both English options occupy eight blocks. The test checks the two differing menu frames explicitly. It requires matching pause, resume, close, selection and outcome frames. Wait transfers to `40D` at `FA:58D3`. Prepare returns inline at `FA:58D5`.

## Evidence and limits

- The [read-only observer](../tests/mesen/cartridge.lua) records 24 draws and the width-table reads in `english.tsv` on each ordinary choice route. The checker compares every block with the independently composed English tiles, including the tile map, palette, option lists, screen positions and visible pixels. The earlier [memory preview](dialogue-font.md) supplies the reviewed choice hashes. The prompt has its [own reference](../tests/mesen/cartridge.json).
- The five `mesen-english-*` cases never load `latin.bin` or the Lua preview routine. The ordinary choice routes use controller input after reset initialization. Two isolated cases change a story flag to reach blocked exits. A third substitutes the request for the neighboring door event. The latter three must draw no English blocks.
- The other neighbor, `400`, is exercised on the return route. Its 126 dispatches remain checked. The game still enters `842` on the first visit. The Japanese conversation after Wait exercises the original font code after the English scene.
- Mesen uses the existing reset fixture. The [compatibility tests](english-cores.md) cover English cold boots and both choices on three libretro cores. The [save suite](savegame.md) checks slot one after Prepare. Physical hardware, other scripts and any reuse of the candidate space outside the tested routes remain open.
