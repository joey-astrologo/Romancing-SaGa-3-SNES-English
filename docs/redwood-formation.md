# The two-member Formation menu

[Paired screens](../work/redwood-formation/balanced/index.html) · [Verification](../work/redwood-formation/balanced/results.json)

Katarina and Souffle can switch between **Free For All** and **Vivifier**. Both choices, the current formation above the list and the short label during repositioning now use the corresponding Steam spelling. The local formation records are 30 and 31. System record 286 supplies the literal prefix “2-Person Form: ”. With the approved Bold face, the choices occupy 65 and 40 pixels in the existing 104-pixel fields. The full captions use 151 and 126 pixels in the original 176-pixel field.

The [private layer](../tools/redwood_formation.py) requires the [Redwood Skills image](redwood-skills.md) `b031393c`. It does not use the [queue diagnostic](redwood-queue.md). The resulting image is `0e59c347ee6314a658c6503a0b7e6383728d19f6d5647591bd0501d11664d483`.

## Drawing and timing

The original records at FD:0122 and FD:012C stay intact. C2:E66E handles the list, C2:E71B the top caption and C2:E77C the isolated active formation. The [helper](../asm/redwood_formation.asm) checks the source, original ten-byte slot size, panel dimensions and position. The long heading also checks the formatted two-member count. All other requests delegate to FE:AADA. Code and graphics fit in the verified mirror at 5D:A280–ACBF.

Drawing all seven Japanese characters and then replacing them added a frame. The revised helper starts with the second glyph at its original coordinate, restores the pointer and width, and copies both 2bpp strips. The final loops account for the measured difference between drawing the first glyph and copying its replacement. The original フ extends one pixel into the tall left border cell. That outline pixel returns to the unlettered checkerboard in the English panel. All other border pixels remain unchanged.

## Checks

Two fresh Mesen pairs use [the same ordinary Souffle save](../tests/mesen/redwood_formation.lua). Both start on ID 29. One selects Free For All again and one changes to ID 30, Vivifier. Each returns to the list, closes Formation and goes back to the field. No party edits, formation unlocks or forced name selections occur in this check.

* All 2,681 sampled states agree on each route. The 4,952 and 4,895 brightness writes keep their values, frames and scanlines. The maximum clock differences at the sampled drawing calls are 78 and 66 master clocks.
* Each pair compares 18 full 4,608-byte staging buffers, including unchanged rows, plus CPU registers and direct page. The saved interrupt addresses at 7E:09FA–09FC are pinned separately by digest. All 46 VRAM and party snapshots match the expected replacements, including inactive rows after closing the list. SRAM stays identical.
* The verifier checks all ink and outline pixels for both choices, the selected name and the full heading. The same button schedules reproduce the same active formation in each language.

To recheck the archive run `python3 -B -m unittest tests.test_redwood_formation`. To repeat from scratch, pass a fresh absolute folder to `tools.redwood_formation.replay(folder)`, then `tools.redwood_formation.gallery(folder)`.
