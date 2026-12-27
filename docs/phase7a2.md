# Phase 7A.2 · Japanese resource search

[Private report](../work/phase7a2/index.html) · [Measurements](../work/phase7a2/audit.json) · [24 tests](../work/phase7a2/tests.log) · [3 dashboard checks](../work/phase7a2/dashboard.log) · [Earlier English comparison](phase7a.md)

The approved search compares the unheadered Japanese v1.1 source and the verified Blackberry image. Neither the staged ROM nor the patch changed. The search found no new confirmed instance of untranslated Japanese in ordinary play. It did establish that Japanese material remains in the ROM.

## Findings and next checks

* **Hidden panel.** At C3:33F9 the unconditional branch skips the mass combat diagnostic. Mesen followed this branch on both images after an assisted entry. Changing only file offset 0333FA from 38 to 06 in disposable test images exposed the Japanese labels at FA:B204, B20E, B218, B242, B22E and B23E. The nearby FA:B226 message has separate [English coverage](../tools/army_match.py). Leave the diagnostic alone unless a normal route reaches it or the owner requests debug localization.
* **Rank tiles.** FE:FA00–FBFF retains 32 tiles. The assisted Zweig trace covered entry, formation, the fight, loss and return to town. It registered other small-font reads through FE:ABCF and none from the rank strip. Check a winning run and later rounds. The association with Zweig is a hypothesis.
* **Additional formations.** FD:0140–027F has 29 copies from the first block and three numbered four-person placeholders. Three byte sequences look like long operations targeting the middle of entries. No executed reader was identified for those targets. Monitor this range when changing party size or formation.
* **Staff glyphs.** A second sheet at FA:6000 includes names and roles. The [staff sequence](../tools/staff_roll.py) uses 63 of 69 directory entries. The English cards and the earlier [ending captures](../work/blackberry/ending/index.html) remain the visibility evidence.
* **Existing queue.** Preserve the 126 partial matches and eight control-only entries for scene review. Keep the [Phase 7A](phase7a.md) limits and progress estimate. No edits or new project stage are implied.

## Reproduction and limits

Run from the project root with the private inputs, extraction database, Cumin ledger, Phase 7A measurements and Mesen fixtures available.

```sh
python3 -B -m tools.japanese_discovery
python3 -B -m unittest tests.test_japanese_discovery tests.test_sprite_streams tests.test_event_rebuild tests.test_bracket
python3 -B -m unittest tests.test_cumin_progress
```

The runner creates missing capture directories and verifies the image hashes and observed paths when reusing them. For fresh captures use a new directory with `tools.japanese_discovery.run(folder)`. All offsets in JSON are decimal file offsets except event destination addresses, CPU traces and formatted strings. Bounds are half-open. The report converts original offsets to CPU addresses in C0–FF.

1. Decode all original script boundaries, compare the accepted IDs against the installed selector table and ten native paths, and rerun branch guards. Retain grouped Steam associations. Bind the prior menu and release evidence by input and output hashes. Verify each fixed slot against the original bytes. A source suggestion does not establish that the game uses it.
2. Test each possible starting byte in the 4 MiB Japanese image for three- and four-character native patterns of at least four bytes with two distinct characters and Japanese content. Also search for four Japanese characters in Shift JIS. Independently flag runs of eight kana with at least five different byte values and three successive mapped kanji with differing low bytes. Merge overlaps. Retain the nine outside word matches and the 1,671 weaker runs. These are leads, not translations or an exhaustive transcription.
3. Find nondecreasing 16-bit runs on both alignments with at least ten steps, eight increases, a span of 20 or more and gaps up to 192. Score same-bank, immediate, rounded-page and bank+0800 bases. Check the actual nine FD directory bases, including the two menu index arrays. Log candidate long loads and comparisons and immediate C5:DD03 menu calls. The FA:B6F1 run feeds a numerical comparison at C3:2B1A. FA:A53F, A557 and AEDD contain tile-like sequences. Coincidental offsets into scripts are possible. Short, indirect and constructed addresses can escape this method.
4. Inspect every original byte alignment for exact nontrivial font shapes with 16- and 128-byte half strides and the full rank tiles. Compare decoded battle graphics with the approved replacements. Expand large sprites, army maps and the FF:0E44 packed layouts. Search index and attribute planes separately. This is a targeted graphics survey. It cannot identify every novel font, image, encoding or compression format. No exhaustive OCR or complete game traversal was performed.

The event round trip already provides a starting point for a separate matching disassembly. Its current builder preserves the rest of the source image. A fully labeled 65C816 codebase is a separate future project.
