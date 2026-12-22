# Katarina’s dialogue font and window

**The official English prompt and both choices fit the existing window in event `401`.** This test uses a small original bitmap alphabet and the wording from the local remaster. The game draws its Japanese menu first. The preview replaces the finished tiles in Mesen memory and lets the normal input handler select either answer. No English script or font is installed in a ROM.

## Reproduce the preview

```sh
python3 -m tools.build
python3 -m tools.regression --font --jobs 3
```

Pass the printed run folder to `python3 -m tools.gallery` and open `work/screenshots.html`. The first two buttons compare each highlighted row with the same frame of the Japanese game. The [full suite](regression.md#run-locally) also checks relocation, battle, business and core startup. The relocation and font cases run separately.

## What fits

The medium window contains three lines of nine 16×16 blocks. That gives 144×48 pixels of text space. Each line of the preview uses eight blocks, or 128 pixels, including its outline. All three lines leave the final block clear. The preview reuses the 24 blocks allocated while printing four Japanese lines. The first three blocks scroll out of view before selection.

| Line | Remaster row | Characters including spaces | At 14 px each | Proportional width with outline | Space left in 144 px |
|---|---:|---:|---:|---:|---:|
| Prompt | 62400 | 21 | 294 | 119 | 25 |
| Wait | 62406 | 21 | 294 | 113 | 31 |
| Prepare | 62408 | 22 | 308 | 117 | 27 |

The fixed-width column gives the theoretical advance before wrapping. The proportional column measures through the last ink pixel plus its border. The [pilot alphabet](../tools/latin.py) has 23 characters including spaces and punctuation. It uses 174 bytes of row masks before any index, width or bearing table. Letters advance by the ink width plus one pixel, spaces by four. Capital letters begin on scanline 2 and most lowercase letters on 5. The common baseline is 11. Descenders reach scanline 13. An extra pixel on each side supplies the outline.

The [layout code](../tools/font.py) checks the English source controls, reads the three strings from `messages.en_cells` and rejects unsupported characters and clipping. The test keeps the official wording. The English prompt uses one row, while the Japanese prompt uses two and scrolls its first row off when the second option appears. The preview shows the final choice window only. The pause and the initial prompt still use the Japanese script.

## From the Japanese script to pixels

The following addresses apply to the supplied Japanese Rev 1 cartridge. CPU addresses include the bank. File offsets exclude any copier header.

1. The dispatcher at `C0:1BC6` sends single-byte characters to `C0:1C29` and prefixes `20–23` to `C0:1C50`. Both paths call `FF:1F7C` with the glyph code at `$8D` and the script pointer already past the character.
2. The routine subtracts `50` from single-byte codes or `2000` from double-byte codes. For index `i`, the glyph starts at file offset `2C0000 + (i // 8) × 256 + (i % 8) × 16`. The reader at `FF:2006` takes two one-bit halves per scanline. The right half is eight bytes after the left. The lower tile row starts 128 bytes later. Each glyph reads 15 scanlines. The test observes 30 reads per glyph and 25 glyphs per visit to the menu.
3. The routine builds a foreground and a one-pixel outline using the four orthogonal neighbors. The two-bit tile uses index 3 for ink, 1 for the outline and alternating 0 and 2 for the window fill. At `FF:277A` the horizontal phase advances by 14 modulo 16. The next block cursor and the ink position differ because a partial block can still receive pixels.
4. For this window `7E:D5C0–D5C1` contain 9 columns and 3 rows. `D5C2–D5C3` hold the cursor, `D5B1` the phase and `D5BA` the map word address. A separate boundary probe fed eleven copies of code `5B` through a temporary RAM text stream. Glyph ten began in the last block at map word `2952`. Glyph eleven started the next row at `2982` with phase zero. The automated Japanese replays use the original script.
5. The BG3 map starts at VRAM word `2800`. The first text block is at word `2942`. Each new text line adds `40` words. Pattern data starts at VRAM byte `6000`. Each 8×8 tile consumes 16 bytes. Four tiles form a 16×16 block. Visible text starts at screen x 16, with row origins at y 79, 95 and 111 in Mesen’s 256×224 capture.

## Highlight and input

The option handler at `C0:1F55` records the upper-left map words at `7E:D502` and `7E:D504`. After scrolling, the two origins are `2982` and `29C2`. Each 32-byte record at `7E:D3C2` and `7E:D3E2` starts with a block count followed by tile references. The Japanese choices use seven and six blocks respectively.

The code at `C0:3835` changes the palette bits of the selection. The routine at `C0:38AE` expands each reference to a four-tile block for the map update. In this room ordinary text uses attributes `2400`, highlighted text uses `2C00`. The letters can pulse without changing shape.

At frame 9210 the [isolated preview](../tests/mesen/font.lua) loads 1,536 bytes of prepared pattern data into VRAM, updates the three map rows and sets both option records to eight blocks. It leaves the selection index and story flags alone. The first row starts highlighted. The controller presses Down in the second replay. Both captures at frame 9260 precede confirmation. The game then dispatches to `40D` or returns inline, as in the [original choice](dialogue.md#the-choice-in-monikas-room).

## Evidence and limits

- `font.tsv` contains each return position, glyph code, window dimensions, cursor, tilemap origin, phase and 30 observed ROM addresses.
- `prompt.bin`, `original.bin` and `options.bin` each contain 384 map bytes, 2,048 pattern bytes, two 32-byte option lists and two origin words. The checker resolves each tile, compares the two bitplanes, then checks foreground coordinates and the selected color against the live screenshots. The normal Japanese captures retain their existing hashes.
- `mesen-font-wait` and `mesen-font-prepare` each hold a private `latin.bin` and three captures. Only the options capture has a new reference in [font.json](../tests/mesen/font.json). The prompt, result, gameplay trace, Japanese glyph reads and pre-substitution snapshots must agree with their Japanese counterparts.
- The emulator writes the complete preview in one step. This gives no cartridge timing or transfer budget. The [cartridge test](english-cartridge.md) now draws the prompt before the pause and reveals both options with the game’s own selection logic. It checks the results against this preview. The [compatibility tests](english-cores.md) cover this menu on three additional cores. Broader character coverage, line wrapping, renamed characters, other window sizes and real hardware remain untested for English.
