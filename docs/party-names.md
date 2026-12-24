# English defaults in the party and equipment menus

[Compare the Mesen captures](../work/party-names.html) · [Shared renderer](../asm/party_names.asm) · [Checks and builder](../tools/party_names.py)

Julian, Ellen, Sarah, Thomas, Khalid, Mikhail, Monika and Katarina now have English display names in the high-resolution party list and equipment header. This change leaves the character selection, profile call, keyboard, Japanese name records and saved bytes intact.

## Lookup

The game supplies its lead actor's eight bytes from `7E:F300`. For a companion it reads `FD:1480 + 8 × actor ID`. The party and individual equipment calls at `C5:DA27` and `C5:DABA` now use a wrapper at `C5:2AA0` that reads the actor ID from `7E:F000,X`. The wrapper passes it to a shared routine at `C5:2A30`. Code ends at `C5:2AA9`. The eight padded English labels occupy `C5:29A0–29DF`.

The shared routine takes a 16-bit actor ID in A, 16-bit X and Y, the eight-byte source pointer in direct page `$75–77`, a field length of eight in `$06` and the normal destination offset in `$0A`. It preserves the source pointer, X, Y and register sizes. A slot caller must pass the slot's own actor ID.

All eight bytes must match that actor's Japanese default before the routine draws the corresponding English label. Other player names keep their original source pointer. The English keyboard's capital marker selects the English renderer for custom names. The native renderer handles other names. No additional save metadata is needed. As a result, a custom name byte-for-byte identical to that same character's original default is indistinguishable from the default.

## Checks

Run `python3 -B -m unittest tests.test_party_names` for offline checks. Run `python3 -B -m tools.party_names` with the local sources, WLA-DX, Mesen and the three libretro cores to reproduce the gallery and emulator results.

- The [normal route](../tests/mesen/party_names.lua) boots Katarina, opens the party menu in her room, enters equipment, opens replacement and returns. Her name uses all eight cells. All 448 foreground pixels at native vertical resolution match Bold. The final ink column is 124 of 0–127.
- The [assisted cases](../tests/mesen/party_names_case.lua) start from each cartridge's own room checkpoint at frame 7800. Seven cases switch the lead ID and name. Eight add a companion copied from the lead and select that second row with the controller. Portrait, stats and equipment are test data. These runs check both pointer sources for all eight names.
- Five more cases exercise Abcdefgh, eight W's, the original keyboard's あいう, Julian's Japanese name assigned to Katarina, and a one-byte change at the end of Katarina's field. The checker compares custom name buffers directly with the previous cartridge.
- Across 21 paired routes the verifier compares 71 trial draws, including the complete 512-byte staging buffers. It checks the name bytes, actor pointers, destinations, tick sequence and five menu screens per route. It excludes the moving portraits and pulsing pointer from comparisons outside the text.
- Snes9x, bsnes and bsnes2014 Accuracy independently play the unassisted equipment route to frame 8160. The checker compares the entire screen outside the name and accounts for the blended column edges in bsnes.

The standalone builder applies `tools.party_names.edits(image)` to the Names preview. For a combined test use `replay(root, base, image)`, then `verify(root, base, image)` and `gallery(root)`. The control can retain the shared code for save slots while keeping only the two party calls on their old targets. The standalone trial SHA-256 is `da474ac3f0dca71be48422fa6d3f55d71c24af499f8faaf1ae236e44562b3099`.

This trial tests menu display. It does not establish full character routes, scripted renames or interchangeability of English-name saves with older builds. Keep separate save directories as described in the [Names preview](preview-names.md).
