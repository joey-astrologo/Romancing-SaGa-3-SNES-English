# Clove verification

[Progress and screenshots](../work/clove/snow/index.html) · [Story tracker](../work/story-map/clove/index.html) · [Results](../work/clove/snow/results.json) · [Console checklist](hardware-clove.md)

## What changed

[Clove](../tools/clove.py) combines the final two Pidona door records, the compact equipment numbers at shops, two forge prompts and the corrected battle dispatch. The private 8 MiB candidate is `5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b`. The private files under `build/latest-build` still use Juniper Events for the standard 4 MiB build.

Steam 65586 and 65624 join 65575 and 65600 in event 531. The script occupies 534CC0 through 534FE1. Its 136 additional glyph markers bring bank 53 to 2,901. All 3,072 event slots and the 391 bank 55 markers remain under test. The tracker now has 361 Steam records in 130 scripts. Controller visits went from 131 to 152 scripts across eight openings. Of these, 69 have some English. Entering a script can skip one or more branches.

[Thomas’s route](thomas-pidona.md) reaches the door on a cold start with an edited name. The 137,415-frame recording includes 13 victories and a 500-aurum purchase. The controller trace agrees with Cinnamon until the first translated clue at frame 126,466. Two progress updates happen nine and four frames later. The route ends with one jewel, 2,620 aurums and control outside the inn at frame 136,221. The 20 memory samples agree on the party, inventory, flags and random state. All 13 changed screenshots are in Pidona.

The separate Katarina test supplies a quest prerequisite. It checks the seven waits and exact letter pixels with the untouched party, eight default names and eight typed names. The 17 pairs total 42,840 frames per side. Control returns at 2,114 in each pair. The same nine room outcomes and four clue branches pass on the combined cartridge. The shop hook changes return addresses on the stack. The checks compare every other byte of those snapshots and pin the affected traces.

## Battle timing

An earlier Impale change altered Thomas’s third victory. The [four-run comparison](../tools/clove_forest.py) plays the same 47,001 inputs on Cinnamon, a control without Headbutt or Impale, a Headbutt-only control and the initial combined trial. The first three traces agree. The initial trial differs at frame 19,466 during Scratch, initially in one byte at 09FA. The random state first differs at 41,226 and funds at 45,755. Keep these traces as a negative test. Use Clove for play.

The [repair](../tools/clove_impale.py) restores the earlier path below Impale and corrects the timing of Peck on both a matching actor and a different one. Two successful Peck snapshots contain an interrupted program counter two bytes further on in the same loop. The test checks the loop and the exact saved address. All six camp battle traces now match. The palace comparison changes 68 of 6,684 frames for the upper Headbutt and Impale labels. The assisted Impale call and the following native action return on their original clock. For the deliberately wrong actor, the return is 228 master clocks later on the same line. The lower enemy labels remain a separate trial.

The [42-spell comparison](../work/clove/snow/spells/index.html) checks 125,830 brightness writes. Clove reproduces the Cinnamon trace, including the original timing of the 36 writes that differed in Nutmeg.

## Shops

The [stat comparison](../work/clove/snow/shop/index.html) checks 60 fields, 93 snapshots and 10,983 states. The shop overlay is built from the clean parent before the forge uses its spare space. The verifier checks each patch location on the combined control and rebuilds the complete image. The [forge comparison](../work/clove/snow/forge/index.html) checks 2,732 states, 20 settled frames and 22 during the first redraw. The shop fixtures supply inventory and unlock conditions. The controls then select, cancel and buy. The Falchion costs one Crescent Blade and 2,000 aurums.

## Rechecking

Run `python3 -B -m tools.clove_preview --stage` to rebuild the six images in memory, verify the recorded evidence and regenerate the report. The hardware file is created only after verification. A conflicting file stops staging. Use `python3 -B -m unittest tests.test_clove tests.test_clove_forge tests.test_pidona_muse tests.test_thomas_pidona` for focused checks. The [recording jobs](../tools/clove_suite.py) collect new emulator traces separately. Keep earlier controls and the original failed timing experiment intact.
