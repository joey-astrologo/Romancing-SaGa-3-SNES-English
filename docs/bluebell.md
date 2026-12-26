# Bluebell · Loanne and Yarmouth

**Held trial.** No ROM or patch was staged. Both palace routes show a temporary memory difference for 226 frames. [Private comparison](../work/bluebell/index.html) · [All bedroom visits](../work/hibiscus/shadow/final/index.html) · [Battle pairs](../work/bluebell/046863d9/battle/index.html) · [Checks](../work/bluebell/diagnostic.json)

## Loanne

The two doors keep their original entries in FB. The game only starts the translated messages after the native eligibility checks. Three more scripts in 4D handle Shadow’s reply and the reports. The fallback at 6B:0967 now goes to the bedroom guard at 6B:0A30. The next free rejection point is 6B:0A87. There are 242 new glyph positions and 4,846 in this bank.

[Room notes](hibiscus.md) separate the two walks with Julian from the assisted checks that supplied Mikhail’s permissions. All twelve paired exits agree. Rest takes six frames longer to finish drawing, with the same three-frame wait for a fresh tap. A held button repeats after 18 samples on both. Calling Shadow uses an additional manual advance. The Ryblov order keeps the full sentence on screen during the original delay. The earlier one-row template lost the start of Shadow’s reply. The corrected trial shows the full 102-pixel phrase on the middle row and retains the speaker tail.

## Yarmouth

[Battle notes](jonquil-battle.md) cover seven requests for six labels. We checked 68 altered frames after Matador and 132 after Piercing Lightning. The two other timing differences in isolated active requests were two master clocks for Kick and 16 for Soilfish, both within the same scanline. Some synthetic misses move by one scanline. The original battle logic, encounter results and party state agree. The window at 120B still covers part of another enemy, as it does in Japanese.

## Verification

The builder compares three orders of applying the translations. The CPU probe tests 4,713 cases including 3,667 earlier ones. The 91 government visits, outpost encounter, kitchen route, palace and workshop controls are separate from the 12 bedroom visits. Reproduce the trial checks from the retained local files with the following commands. Physical testing remains deferred.

```sh
python3 -B -m tools.bluebell_stage
python3 -B -m tools.bluebell_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_bluebell tests.test_hibiscus_shadow tests.test_jonquil_battle tests.test_cumin_progress
```
