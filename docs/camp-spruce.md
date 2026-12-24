# Julian’s question at the war camp

[Compare the two controller routes and the name edits](../work/camp-spruce-review.html) · [Builder and verifier](../tools/camp_spruce.py) · [Tests](../tests/test_camp_spruce.py)

After Mikhail gives the party supplies, Julian’s route takes a different branch from the regular room fixture. This pass follows the jump from 853 into 854 and translates Steam line 61311.

> Can we protect Lady\
> Monika\
> on our own?

The question expresses Julian’s doubt that so few people can keep her safe. The name occupies its own row so an eight-byte player name fits. The next exchange, line 61327, still uses Julian’s native name lookup and Japanese dialogue.

## Layout and live names

[The name guard](../asm/camp_spruce.asm) checks the saved script bank, event, return cursor, script limit and all three default-name bytes before drawing Bold. Event 853 keeps its existing “Guard Monika” mask. That mask includes a space before the name, which put Monika four pixels to the right of both other rows in the first 854 draft.

The aligned version borrows the greeting’s “Monika,” graphics from 852. On copying the last block it removes the comma and its outline from six pixel rows. The stored greeting remains intact. All three English lines start one pixel inside the text area. The 189-byte guard fits before the old masks with three bytes to spare. Its separately assembled 200-byte expanded version recognizes 853 in bank 43 and 854 in bank EF.

Edited names still use the native renderer. The [assisted fixture](../tests/mesen/camp_spruce.lua) tests a three-byte edit and an eight-byte edit beginning with Monika’s original bytes. The latter tests that matching the prefix alone cannot activate Bold. It temporarily substitutes WRAM during the live lookup and restores it when the name buffer is ready. This bypasses name entry.

## Branch and timing

Snes9x follows Julian from power-on with controller input only. The second run delays advancing the following reply. Mikhail and Khalid serve as controls on other routes. Across all four runs the verifier compares 71,020 field samples per cartridge. Only the two new question captures may differ among 147 pairs. Their lettering must match the expected pixels, and everything outside the text area must remain unchanged.

| Checkpoint | Snes9x, Julian | Mesen, default name |
| --- | ---: | ---: |
| Branch from 853 | 26,996 | 14,227 |
| First instruction of 854 | 26,997 | 14,228 |
| Read Monika’s name | 27,016 | 14,247 |
| Resume after name | 27,021 | 14,252 |
| Wait for input | 27,033 | 14,263 |
| Advance | 27,061 | 14,382 |

Two short skips occupy the original honorific instructions before the next line break. Moving all six skips after the text kept the instruction count constant but changed Snes9x’s polling and background animation. The chosen placement preserves the repeated sample on frame 27,026 and both schedules agree through the end of the run.

The Mesen test redirects a room interaction to 852. At the 853 comparison it changes flag 30 to 12, restoring the original byte as soon as 854 is selected. This selects the same destination as ordinary Julian play while retaining the original interpreter, nesting depth and saved 852 cursor. The verifier checks the return at frame 14,761 and continuation at `ED:6A83` one frame later. It also checks inventory grants, the earlier Monika guard and the other 31 page dumps.

The room places most of Julian’s window below the visible screen. The gallery decodes the complete tile patterns from video memory using four fixed colors. Each translated question must match all 108 tile patterns, including the expected native glyphs for both custom names. The separate Snes9x captures show the full window at its actual map position.

### Eight-byte name

Linden adds two Japanese honorific glyphs after an eight-byte name. The last glyph wraps onto the third row, then the explicit newline scrolls the window and removes the first row. Spruce puts the title before the name and skips those two glyphs. All three lines stay in the window. In this assisted case Spruce waits at frame 14,268 and Linden at 14,270. The standard input advances both at 14,382.

Two additional paired runs each send one extra A pulse, first at 14,268 and then at 14,269 in a separate run. Neither pulse changes the instruction trace for either image. Both advance at 14,382 and return at 14,761. These probes cover a single-frame press at each affected frame with the temporary eight-byte substitution. Held inputs and arbitrary controller schedules remain untested. Both ordinary Julian schedules have identical wait timing.

## Storage

The 183-byte event copy starts at `EF:8800` and ends just before `EF:88B7`. Its lookup at `EF:8839` returns to `EF:883B`. The first wait is at `EF:8860`. The original 52 event copies are unchanged. The directory grows by seven bytes and the grouped index is regenerated. The CPU sweep checks all 3,072 event IDs, including 53 translated destinations and 3,019 stock destinations.

The eleven new Bold blocks use the EF overflow bitmap. This brings the total to 118 translated passages and 1,626 markers, comprising 1,540 in the main pools and 86 in the overflow regions. The EF overflow pool retains 1,353 bytes.

## Reproduction

Run from the project root with the local game inputs, message database, assemblers and emulators. The final command checks the saved standalone evidence.

```sh
python3 -B -m unittest discover -s tests -p test_camp_spruce.py
python3 -B -m tools.camp_spruce --presses
python3 -B -m tools.camp_spruce --presses --recheck work/camp-spruce/aligned
```

The standalone dialogue SHA-256 is `621cfbcb37de208c2ee46789acca2731484433df77e1e2c8b568a64880261f0e`. Integrated checks use the same comparison against Linden.
