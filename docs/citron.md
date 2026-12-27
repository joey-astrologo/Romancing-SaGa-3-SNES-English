# Citron · Kyrdlund and the party’s final statistics

[Comparisons](../work/citron/index.html#scenes) · [Measurements](../work/citron/verified.json) · [Tests](../work/citron/tests.log) · [Speed](../work/cumin/progress.html#pace)

## Two greetings

The map reader at C0:3E0E loads only the actor fields selected by the next mask. Later actors can reuse the previous conversation ID. The [compiler](../tools/citron_scene.py) walks the 662 distinct map records selected by 896 pointers. All three assignments of 001 are in Kyrdlund, place 19. All twenty assignments of 0AE are at the Matriarch Mausoleum, place 60. No direct call from another archived script targets either event. Steam 42317 uses the map token. We bind it to the verified Kyrdlund slot. The identical Japanese welcome occurs in many pubs. Here the map, trial speaker and neighboring Hunter’s Trial text point to Steam 69993.

The original 4D preset in 001 also controlled the random exits. A narrow panel split “sacrifice” and scrolled away Nina’s introduction. The replacement 4F 1D sets a wide panel before the same flag 86 branch. Both draw sizes remain intact. Mesen supplies the draw seed and flags. Outcomes cover both greetings, 002 through 007 and 004 returning to 002 after the quest. The 6AA butterfly ending is already accounted for in [Vervain](vervain.md).

## Final party panels

Steam 34223 and 34267 through 34363 supply 14 row labels. The SFC selects the final party names and statistics in AE6, AE8, AEA, AEC, AEE, AF0 and AF1. Preserve the 14 calls B1E through B2B, conditional suppression of zero values, list scrolling, party addresses, item and character controls, pauses and staff command. The live identity for the five other members comes from each party slot’s name ID. The leader uses the existing name renderer. AF0 uses the original two fixed names. Review [the two shortened labels and WP](editorial.md) and [placement](spacing-review.md) in editing.

[The FD extension](../asm/last_status.asm) starts on the final miss at 49:952A. Reserve 49:D400–D509, D600–D697 and D700–D9FF. It checks the bank, end and template span. HP uses a word at EF00. Other rows use just the low byte. Numbers advance seven pixels per digit and share the existing decimal routine at 75:F648. The [CPU sweep](../tools/citron_check.py) checks all 42 names in all five positions, word and byte boundaries, out-of-scope calls, all previous treasure inputs and Zweig prices.

## Verification limits

The assisted scenes use the opening room and supplied party records. All 25 dialogue and panel screens match 57,701 expected white pixels. State, random outcomes, party lookups and pauses agree. Maximum is a stress case forcing every row to appear. Both games scroll the name and early rows away. The back-to-back panels and final handoff both preserve 513 frames after the last line. A separate jump to the unchanged final eight bytes of AF1 shows the same first staff card on both images at frame 1113.

Play the full ending with the actual backgrounds, actor positions, earned stats and credits in Phase 7. The registration, dream inventory and optional Godwin report remain separate. The ledger adds 16 records in 16 scripts. Seven name-only callers receive no additional credit.
