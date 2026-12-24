# Testing Julian’s branch across script banks

The [8 MiB test layout](../tools/spruce_expansion.py) keeps event 854 in EF at its original Spruce address. The primary EF pool, including 853, moves to 43. As in the [Linden trial](linden-expansion.md), the three relocated pools hold 47 events, 24,364 bytes and 1,551 English markers. The separate 4 MiB playtest remains the reference for timing and saves.

## A failed lookup

The marker for an English block is a single bit. A zero bit means the interpreter should continue with the original glyph code. Two paths could read the same EF bitmap after relocation. A lookup in bank 43 could select a block belonging to EF, and a Japanese character in EF could pass through the same dispatcher again.

The first trial stalled on the Japanese text following Julian’s question at EF:8872. The 4 MiB image continued normally. The [fix](../asm/event_bank.asm) sends a missed bank 43 lookup past the EF extension. For actual EF lookups the new branch checks the bank, mode and cursor range, uses the existing bitmap at E1:5B40 and tests the bit locally. A zero now goes directly to the native renderer.

The [layout verifier](../tools/aspen_expansion.py) checks the dispatch instructions, the 183-byte event, its surrounding pool and the bitmap. Tests flip individual bytes to simulate a return to the old loop and accidental writes to the mirrored region. The extended name handler occupies 200 bytes at 45:0000 and distinguishes 853 from 854.

## Verification

- Compare the [3,072 actual lookups](../work/spruce3/expanded-final/selector/lookups.tsv) with the 4 MiB table, including 53 replacements. Exercise a separate fully populated directory.
- Sweep 244,226 cursor cases, including all 1,536 positions of the overflow area. All eleven markers must resolve in EF in the text mode used by this scene. None may resolve through the bank 43 alias.
- Match 48 scenes and 491 page buffers against the corresponding 4 MiB runs. Check the frame, saved cursor, inventory and display operations for each mapped address. Require every relocated marker and every new EF marker to execute.
- Separately check the original 853 branch and Julian’s 854 branch with the default and both edited names. The first branch covers 35 pages per name and the second covers 32.
- Compare field, save and reload on Snes9x, bsnes and bsnes2014 Accuracy with the 4 MiB results.

The [Spruce command](regression.md#spruce-preview) rebuilds this experiment together with the private preview. Its SHA-256 is `d507c51a61faebcd18115748b709a9055b0487214897b07863114ee3fce03f42`. Treat the expanded layout as experimental until tested on an FXPak Pro.
