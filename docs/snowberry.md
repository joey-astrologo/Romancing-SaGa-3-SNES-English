# Snowberry · Protagonist endings and the theatre recital

[All 18 comparisons by route](../work/snowberry/index.html#scenes) · [Measured holds and hashes](../work/snowberry/verified.json) · [Regression tests](../work/snowberry/tests.log)

The private 8 MiB ROM builds on Thistle. Apply the IPS to unheadered Japanese v1.1. Reproduce with `python3 -B -m tools.snowberry` using the stored captures, or call `tools.epilogue.capture` on both builds for each entry in `CASES`.

## Coverage

All fourteen protagonist scripts AF2–AFF and the stage recital B1B use the Steam text. The 76 distinct records include two previously translated replies in AF3 and AF5. Count 74 new records and 13 more scripts. Five lines have two name variants, for 81 English versions and 91 timed text segments. The Japanese fragment at 32297 has no separate English text and is included in 32294. The short hold before Katarina finishes her refusal remains. In the stage recital, Steam moves the live name from the second line to the first.

The original selection flags determine which ending plays. AF5 uses either Julian or Monika as the live name. AF7 chooses between the name Sarah and the player’s version. Mikhail’s title follows both original prestige tests. The king’s first speech exceeds the one-byte branch range and occupies previously empty A3F. The tests check both title destinations and every added speaker branch.

## Checks and limits

All 1,481 marked text blocks decode to the expected Bold graphics or live name templates. The first AF7 trial revealed a limitation in the bank 4D reader. It rendered white blocks for a custom name. No live templates were present in that bank on Thistle. AF7 now uses bank 61 and the shared field allocator rejects live templates in 4D.

The 18 paired Mesen runs seed the leader, name and relevant flags before AF2 or B1B. The game loads the ending maps, branches, runs its own automatic waits and returns without further input. Tests compare the selected events, maps, quest flags and returns. All 104 English screens match their exact expected foreground including retained lines and adjacent speakers. Timing checks measure the next command or return after each hold. The original scenes remain automatic. Longer English pages receive additional reading time.

The assisted setup retains opening party sprites and omits the actual final battle. Check access from real saves, the complete cast and music timing, the stage recital at shorter name lengths, the final status pages and the transition to the staff roll in Phase 7. This batch does not cover every event after the final battle.
