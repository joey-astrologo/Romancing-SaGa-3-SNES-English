# Hickory · The cave at Kyrdlund

[56 paired screenshots](../work/hickory/index.html#scenes) · [Evidence and hashes](../work/hickory/verified.json) · [Regression tests](../work/hickory/tests.log)

Use the private 8 MiB image or apply the IPS to unheadered Japanese v1.1. Reproduce with `python3 -B -m tools.hickory` and the saved captures. To run the scenes in fresh folders, call `tools.kyrdlund.capture` for each key of `ROUTES` on Locust and the trial image.

## What changes

Eight events from 01B to 022 cover the rats, the retreat, the mayor blocking the exit, the locked door and the rescue. There are 34 distinct Steam records. The 122 text variants occupy 140 pages. The checks decode the 15 speaker selections for every protagonist. Three empty script slots A41, A43 and A45 hold parts of the rescue. The script compiler verifies that the original game leaves them unused.

The retreat branches share a Japanese phrase. English uses two complete sentences, so 01C tests the same quest flag before the phrase. The mayor conversation takes nine button pauses instead of five. Nina’s explanation adds one pause. The four automatic waits in 01B remain 32, 64, 64 and 32 units.

## What the tests cover

Eighteen pairs of assisted Mesen runs enter the scripts in the opening room. They compare the entry points, speaker, waits, calls, returns and quest bytes on both builds. The fixture bypasses local map jumps 1002 in 01C and 1001 during the rescue. Both jumps remain in the playable ROM. Check movement, the actual cave backgrounds, battle and onward story during Phase 7.

The rescue advances the rat quest from 4 to 5. If the party has never met Nina, she introduces herself and the game sets her flag. Her next sentence always plays. Knowing Paul leads to 021 independently. The tests exercise all four combinations. The 158 English captures include all 34 records and 70 of the 122 variants. All 162,650 text pixels match.
