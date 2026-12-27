# Cowslip · All fixed army notices

[Comparison and 205 captures](../work/cowslip/index.html) · [Verified image and patch](../work/cowslip/verified.json) · [28 focused tests](../work/cowslip/combined.log) · [Builder](../tools/army_wide.py) · [Verification](../tools/cowslip.py)

Cleome covered 62 of 103 fixed messages. Cowslip adds the remaining 41. Of these, 34 use Steam English and seven use drafts where Steam retained Japanese. The directory now has 106 complete entries of 153 with wording. Sixteen special speech or wait entries, 30 substitution entries and the partially translated attack award remain. The directory also contains 15 entries made entirely of commands and 87 numbered placeholders. The value in entry 36 needs inspection in play.

## Rendering

Eight entries fit with whole-word wrapping or spare columns of the last glyph. In an initial test the end of 82 disappeared at an exact tile boundary. The expanded renderer now covers that line along with 32 other messages.

The original script, glyph count, control bytes and native clock remain in place. After each glyph, the cursor selects either a regular mask or a transfer description. The latter stores the destination, a tile number, graphics addresses and lengths. The program swaps in the new coordinates and restores them after preparing the transfer. It draws the Bold letters and black outline from bank 7C. In bank 65, addresses in the table at or above B000 encode the complement of a transfer description address. The 634 descriptions correspond to the 634 original draws.

The native program uses six DMA transfers. The two tile map transfers stay in work RAM. The other four originally sent part of the preceding letter again. Cowslip uses the same six transfers to draw two or three columns per step with a total of 74 or 136 bytes, as before. Writing the two adjacent DMA settings together leaves room for the new bank check on earlier text. The first wide banner showed a changed random sample. Six fewer master clocks in the delay at the new entry restored agreement.

## Test scope

The assisted Snes9x fixture uses the second army encounter with a message selected in memory. We checked each new row, preceding lines still on screen, and pixels outside the text area. The colored window masks scanline 23 on both versions. Foreground letters start below it. The survey and line captures total 20,812 samples. Formation selection, awards, prompts and the matchup account for another 15,448. No recorded party, army or random state diverged.

Run `python3 -B -m unittest tests.test_army_wide` to validate the retained fixtures, transfer sizes, stored graphics and source data. Run `python3 -B -m tools.cowslip` to regenerate the private pair. Full campaign triggers, hardware and the complete emulator suite remain for Phase 7.
