# Proportional names during character creation

**Press Start to keep the displayed English default.** To rename the character, move down to the keyboard and press B until the original name is gone. The blue letter in the name field shows where the next letter will land. It disappears at eight letters and when you leave the grid. Letters already entered are black. The keyboard itself keeps its fixed grid.

The [Cedar default names](creation-cedar.md) still represent the original Japanese records. Each B removes one original character. For Julian this takes four presses, for Sarah two. During a partial deletion the remaining kana are visible and the game rejects English input. Maple hides the blue preview in that state and on an untouched default. Converting a default to English on the first edit would change the deletion count and the name bytes saved if the player stopped midway.

## How the name is drawn

The [builder](../tools/creation_maple.py) checks the Cedar code, keyboard, font data and free space before writing ten spans. The original character records, keyboard layout, mixed-alphabet check and eight-byte limit stay intact.

- The [shared renderer](../asm/creation_maple.asm) at `EF:3280` reads a name through the long pointer at `$75` and stops on padding byte `$50` or after eight characters. It clears 512 bytes beginning at `$7E:2B28` plus the byte offset in `$0A`. Each 16-pixel cell contains four 8×8 tiles. The call returns the pen position in A and the next destination offset in `$06`.
- The renderer maps each native letter through `C5:2D00`, reads its Bold advance at `FA:5A80` and shifts the foreground from `ED:D000` into two adjacent tiles. Eight capital Ws advance 72 pixels and use 71 pixels of ink in a 128-pixel field. The cursor merge covers the first 80 pixels, including the widest possible eighth letter.
- The [keyboard update](../asm/creation_maple_keyboard.asm) at `F9:9E49` redraws the current name from `$7E:F300`. It looks up the selected key on the active tab and uses `EF:33A0` to add its preview in color 3 at the returned pen position. It queues blue (`$7C00`) for that color and a 512-byte upload to VRAM word `$3EF0`. The exit at `F9:9E50` clears the preview and restores color 3 to zero. The star and weapon pages retain the committed row.
- The confirmation hook replaces the guarded 67-byte span at `C5:2950–2992`. It preserves the default branch and directs custom names through `EF:33F0`. The one-iteration delay there preserves the observed Snes9x opening after entering ABC as Julian. The [party and slot code](../tools/party_maple.py) also calls the shared renderer. Both layers must be removed together for a Cedar comparison.

## Checks

Run `python3 -B -m unittest discover -s tests -p test_creation_maple.py` with the local Japanese cartridge and WLA-DX. The tests compare all 52 glyphs at each of 16 pen offsets against the Bold foreground, check the blue cursor bounds and branch destinations, and reject changes to the expected source bytes or occupied storage.

For the isolated trial, pass the verified Cedar image to `tools.creation_maple.apply(image)`. Its result has SHA-256 `67c9c8f1b4e07ab8fa2be6bc3281e87f007db4cc274412f56e95e97e798ccaf2`. The [combined build](../tools/maple_build.py) adds the other Maple changes and has a separate checksum.

Mesen captures on the isolated trial show Julian's intact default, a rejected insertion, partial deletion, then two Ms with a blue M beside them. Sarah's route shows seven black Ws and one blue W, eight black Ws with no preview, then the same eight letters on the setup pages and confirmation. Snes9x retained the eight opening seed bytes `B0 B6 B3 B5 B0 B8 B1 B2` on the recorded inputs. These observations cover the replay timings only. The [combined input runner](../tools/maple_names.py) also types Julian, JulianA, Abcdefgh, Iiiiiiii and WWWWWWWW from power-on as both Julian and Sarah.

## Party and file names

The [party code](../asm/party_maple.asm) uses the existing one-bit roster masks for all eight default names and the shared renderer for custom English names. The comparison checks both versions of the actor name in the reused staging buffer before checking Skills and Spells draws. The 128-pixel field has room for the full eight letters with the approved Bold advances.

The narrow test spelling Iiiiiiii exposed a freeze when loading on all three libretro cores. The interrupt could start reading the palette queue at `$3DDE` while the file menu was still writing colors. The [file hook](../tools/party_maple.py) at C5:CEF0 now constructs the count, all 16 colors and the terminator while keeping byte zero at FF. It publishes the destination last. This hook covers the zero-offset call in the file menu only.

The [interrupt test](../tests/mesen/maple-palette.lua) watches this queue on a restart with the game-written file. At frame 258 the first byte must still be FF even though some colors are written. At 259 the first byte must be 90 and the entire palette must match. At 260 it must be FF again. See the [captured bytes](../work/maple1/samples/palette/trace.tsv) and [side-by-side file comparisons](../work/maple-names.html#load).
