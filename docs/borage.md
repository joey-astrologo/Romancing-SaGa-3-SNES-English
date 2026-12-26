# Two guards in the palace

[Before and after](../work/borage-guards/paired/index.html) · [Live names](../work/borage-guards/paired/index.html#names) · [Measurements](../work/borage-guards/paired/results.json) · [Chicory](chicory.md)

Borage adds Steam records 52387 and 52409 to scripts 44B and 44C. The trial reaches 568 English entries across 199 scripts. These visits follow the Princess Guard interview and remain separate from Cumin’s opening counts.

## Four trips from power-on

Each Snes9x run starts with fresh SRAM. The first 135,253 frames match the corresponding Chicory recording. Julian’s immediate acceptance reaches map 051 earlier than his second answer. Waiting 300 frames on the second path before walking gives the same patrol positions. The remaining button sequences match for the two versions of each visit.

| Acceptance | Guard | Start | Return to play | Position |
| --- | --- | ---: | ---: | --- |
| Immediate | 44B | 135,482 | 135,664 | 48, 168 |
| Immediate | 44C | 135,455 | 135,637 | 136, 184 |
| After Monika asks | 44B | 135,782 | 135,964 | 48, 168 |
| After Monika asks | 44C | 135,755 | 135,937 | 136, 184 |

The four comparisons cover 543,830 frames per build. They check the input tape, activity, map, position, clock, random cursor, party state and both return frames. The original script uses a temporary stack level during Japanese name lookup. The translated event handles each name within its own line. Lettering is checked against Bold and the rest of the scene is identical. The 182-frame conversations include the wait for A. Players can choose their own reading speed.

## Name checks

Thirteen more pairs begin from the same room checkpoint for a further 7,384 frames per build. Eight use Julian as leader and five set Monika as leader. These edits exercise the game’s single custom name slot for each reference separately. They include typed and default spellings, one letter and eight W’s. The two ways of spelling each name have identical lettering. The blinking advance arrow accounts for 20 changed pixels in its eight-by-five area. All 17 pairs finish with identical PNGs. The Monika checks do not establish that she can reach this scene in ordinary play.

## Placement and limits

The original Japanese spans, Steam text, character slots and branch prefix are verified before placement. The scripts keep their original conditional redirects. Only the Julian conversation path is exercised here. The new files occupy 53E418–53E4D3 and 53DD98–53DDE3 including separators. The possible reference at 53E415 is outside the first allocation. All 3,072 event lookups and 229,379 marker results were compared. Two event lookups and 38 new text blocks change. The previous upper bound stays in place.

Run `python3 -B -m tools.borage_check` to verify the image and recordings and regenerate the comparison. Run `python3 -B -m unittest tests.test_borage tests.test_chicory` for negative checks. In an empty capture directory, call `tools.borage_run.record()` and then `tools.borage_run.names()` to record again.

The private emulator image has SHA-256 `3e0e0570e2eef01c9742204a37fe7983ac74176251396c9d0ee0cad8cac89f9a`. It inherits the provisional Sorrel layouts.
