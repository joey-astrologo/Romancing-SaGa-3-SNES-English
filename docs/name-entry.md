# English keyboard trial

For the integrated keyboard use the [Names preview](preview-names.md). This page describes the earlier Menus experiment.

[Keyboard ROM](../build/keyboard-trial/RS3-English-Keyboard.sfc) · [IPS for Japanese Rev 1](../build/keyboard-trial/RS3-JP-v1.1-to-English-Keyboard.ips) · [View the captures](../work/name-entry.html) · [Builder](../tools/name_entry.py) · [Mesen input](../tests/mesen/name_entry.lua) · [Snes9x save test](../tools/name_entry_save.py)

This is a separate trial based on the Menus preview, including weapons. Run `python3 -m tools.name_entry` with the local sources, WLA-DX, Mesen and the Snes9x libretro core. It rebuilds the base, replays 15 Mesen routes plus a separate save and load in Snes9x, verifies the results and writes the self-contained gallery. Use `python3 -m tools.keyboard_preview` to rerun the checks and export the trial in `build/keyboard-trial`. It is separate from the [Commands preview](preview-commands.md). Apply the IPS only to a clean, headerless Japanese Rev 1 ROM. Run `python3 -m unittest tests.test_name_entry` for the offline checks.

**Use a separate save directory.** Battle, alternate menus, scripted renaming and previously created Japanese custom saves still need their own tests. Earlier previews and original cartridges can interpret the English save bytes as Japanese characters. The trial leaves the surrounding Japanese profile options and default Japanese menu names unchanged.

## Controls

To see your own name in dialogue, choose 女 and then サラ (Sarah). Delete her name with B. Enter a name, confirm it with Start and accept the remaining defaults. Watch Sarah’s reply in the first conversation and the invitation later in the tavern. The high-resolution keyboard and profile still have fixed input slots. Dialogue uses proportional lettering.

Move down from the tabs into the letters. Press B to remove characters, including the original name. Use A to enter each letter. Return to the tabs and use Left or Right to switch case. The first English letter is automatically capitalized. A blue letter next to the name previews the current key before acceptance. Start finishes the name. Keeping the original name preserves its Japanese encoding and the existing English default-name substitutions.

## What the checks cover

Mesen enters six custom names through both versions of the keyboard, using identical inputs. Each case checks the profile, WRAM expansion, script timing and the opening reply immediately after the name. The checker compares the actual 2bpp transfers to the Bold reference, including outlines, and the final white pixels to the reference letter shapes. It checks both letter grids against all 52 Bold masks.

| Name | Pixels with outline | 16-pixel blocks | Purpose |
| --- | ---: | ---: | --- |
| Abcdefgh | 50 | 4 | Mixed case, ninth key refused, two dialogue windows |
| IIIIIIII | 41 | 3 | Repeated narrow capitals |
| WWWWWWWW | 73 | 5 | Repeated wide capitals |
| Iiiiiiii | 27 | 2 | Shortest tested full name |
| AAAAAAAA | 65 | 5 | One outline column spills into the final block |
| Zz | 15 | 1 | Lowercase tab first, capitalized FF byte |

The opening checks event `846` through the handoff to `848`. The mixed-case route continues through `84A` into `84B`. The invitation includes a comma immediately after the name. The checker verifies that it appears once at the correct horizontal position, that the following question renders completely, and that the next event starts on the same frame as the previous keyboard. The unedited Sarah route uses the unmodified Menus build as its control, checking the trace, profile and selected dialogue areas.

Snes9x enters **ABC** for Katarina, chooses Prepare, saves to slot one and restarts in a separate process. The test verifies the unchanged 8 KiB save after loading and checks all eight WRAM name bytes, protagonist, HP and story state before and after the restart. The normal prompt and choices appear in the restored bedroom.

The [post-load Mesen check](../tests/mesen/name_entry_reload.lua) imports that same slot and uses Continue. The bedroom prompt normally omits the name. To exercise the saved lookup, the test redirects the dialogue cursor from `FA:585B` to the original `4A 07` command at `FB:1A43` and back to `FA:587F`. It checks the name bytes, both tile blocks, visible ABC and the return to the prompt pause. Only the script cursor is redirected. This assisted lookup does not establish natural dialogue coverage on the Katarina route.

## Encoding and compatibility

The original selectable key bytes end at E5. Uppercase A–Z use E6–FF. Lowercase a–z use 51–6A after an uppercase marker, and 50 remains padding. The original eight-byte field at `7E:F300` and SRAM structure are unchanged. English letters use one byte each. An original Japanese keyboard name cannot contain the uppercase marker. No new persistent flags are required.

The [menu routine](../asm/name_entry.asm) uses the native two page grids at `C5:85C9` and `C5:862C`. The letter arrays start at `FD:FAED` and `FD:FB3E`. The original input path writes one selected byte to `7E:F300 + length` at `C5:8EB0`. The original B handler writes 50. Dedicated calls render the keys, selected character, profile and the party menu. Each stock Japanese name still falls back to the original reader.

The [proportional renderer](../asm/name_entry_vwf.asm) intercepts the stock glyph load at `FF:2001` after the existing default-name and English-script handling. It checks the WRAM source, uppercase marker and player name before composing a block. It uses the dialogue Bold widths at `FA:5A80` and two masks per row at `ED:D000`. The stock interpreter consumes each letter at its usual cadence. Once the last visible block is sent, remaining letters bypass the transfer. The fallback [fixed renderer](../asm/name_entry_dialogue.asm) covers mixed prefixes. The original Japanese font and default-name table stay intact.

The invitation in event `84A` gets a targeted punctuation check at `FC:E59C`. The renderer consumes the separate comma token after composing it with the name. Other adjacent punctuation, inline text, older saves, additional windows and game-wide timing still require testing. No general line wrapping or automatic width adjustment is implied.

To build in memory, call `tools.name_entry.apply(rom, base)` with the pristine Japanese Rev 1 bytes and the Menus image. Pass `proportional=False` to reproduce the older keyboard with fixed 14-pixel spacing. The builder checks the invitation bytes and both Bold tables for the proportional variant, rejects overlapping edits and updates the checksum. It uses portions of `C5:2860–2DFF` and `C6:9100–A383` for storage.
