# Sequoia Formation after Equipment

[Before and after](../work/sequoia-formations/index.html) · [Verification report](../work/sequoia-formations/results.json) · [All formation sizes](redwood-formations.md)

A two-member party could open Formation directly and see the correct Steam caption, **2-Person Form: Free For All**. Opening Equipment, Skills and Spells first left the same caption in Japanese, with both choices in English. The [previous full-list layer](redwood-formations.md) on Sequoia reproduced this behavior.

## Cause and correction

The two-member renderer checks the group size twice. The first check correctly reads one byte. At 5D:A369 the second check used a 16-bit load and expected 0002. The [Mesen probe](../work/sequoia-formations/count/stale/equipment/trace.tsv) recorded the group size at 7E:09D8 as 02 and the adjacent byte as 6E. The renderer rejected 6E02 and left the Japanese caption in place. The same value occurs when returning from placement. The adjacent byte stays untouched.

The [nine-byte repair](../tools/sequoia_formations.py) uses the observed direct page 0900. It loads D8, masks off the adjacent byte, then decrements twice to check for exactly two before the original branch. It preserves the group-size guard, all other record and layout checks, and the original addresses. The [second probe](../work/sequoia-formations/count/fixed/equipment/trace.tsv) still sees 6E02, now with the heading drawn in English.

## Private layers

| Cartridge | SHA-256 |
| --- | --- |
| Sequoia | `4922b7f10b50c5b0bf0e65d78e396dc2ddb394a47a1477ab825941644b8bc074` |
| Full list, including the previous fallback | `2cc8e0113d73c68d3b56ece7622e766b5b7cccc2e12652e75d6b6a25481e0e67` |
| Full list with corrected count | `59c618d401012d4e80f9b6b6a6214a9f4e15258f8fba80302358c1ca3d1c59a4` |

The full-list helper verifies the original hooks, labels, group tables, existing two-member helper and free mirror before using the earlier full-list edits. The count correction is separate so the original Sequoia and the first exploratory combinations remain reproducible.

## Checks

* Eight Formation routes cover ordinary one-, two- and six-member saves, three assisted reductions, and the assisted full list. The same 22,888 state samples, 164 video and party snapshots and all controller selections match the earlier full-list study. The two-member calls differ by at most 24 master clocks relative to the previous overlay. Each of the two routes changes one interrupted address by two bytes at 09FA. The verifier pins both values.
* Two additional routes cover direct Skills and Equipment followed by Skills, Spells, Formation and return to the field. The checks cover 5,362 frame states, 92 video and party snapshots, 1,960 DMA requests and 10,044 brightness writes with matching values, frames and scanlines. The corrected image changes only the 176-pixel caption in the sampled VRAM at frames 2940, 3120 and 3180. The last is fading. Both settled headings match the exact Bold masks. Skills row text and cursor positions still match, with a walking pose checked against nearby captured control frames.
* SRAM images match throughout. The investigation covers these recorded controller routes. It does not test every possible preceding menu or recruitment condition.

For a later composition, use `repair(apply(image))` or apply `edits(image)` and then `repair_edits(full_list_image)`. Run `capture(folder, image)` and `verify(folder, image)` with the same finished image and a fresh absolute folder. Check that the report's `corrected` field is true when requiring the correction. The archived experiment uses `joined` and `fixed` as the capture folders under `work/sequoia-formations`. To regenerate its count observations call `probe(folder, image)` for each version under `count/stale` and `count/fixed`, then `gallery()`. Run `python3 -B -m unittest tests.test_sequoia_formations` to recheck existing evidence.
