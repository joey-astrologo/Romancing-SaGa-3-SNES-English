# Scilla · Live formation and order names

[Gallery](../work/scilla/index.html) · [Build verification](../work/scilla/verified.json) · [Tests](../work/scilla/checks.log) · [Renderer](../tools/army_calls.py)

Entries 6, 7, 67 and 192 use the Steam text. Entry 237 has a draft for editing. The army directory now has 127 complete messages out of 153 with wording. The remaining 26 include the partly translated attack award.

The original selector reads six cells for an order or formation. The normal message renderer gives these up to 86 pixels. Command Retreat alone needs 92. Scilla draws the full name and its punctuation during those six steps and uses the trailing cells to keep the script moving. The 16-pixel order menu and award dispatch stay separate. The label in 67 is centered. In 192 the game draws “Counter...” on the next line. The eight reserved examples retain the digits stored in four SFC test names.

The transfer queue uses the earlier six DMA requests and their original total byte count. The new descriptors start at index 8200 with an address bias into bank 56. The artwork sits in bank 51. Both banks use checked gaps below A000. The first experiment indexed the formation table from the wrong origin and shifted the clock before the test began. The corrected table uses twice the cursor relative to FD5600 and preserves both original mask timings.

The Snes9x fixture changes selectors in a saved battle. The 171 named combinations, eight reserved cases, five original selectors and scroll check total 5,983 samples. We compared the rendered letters against the Bold masks and checked the input arrow, surrounding art and battle state. Another 21,283 samples cover formations, awards, the matchup, prompts, wide messages and timed reports. Natural campaign triggers remain for Phase 7.

Run `python3 -B -m unittest tests.test_army_calls` to verify the retained evidence and `python3 -B -m tools.scilla` to regenerate the private pair.
