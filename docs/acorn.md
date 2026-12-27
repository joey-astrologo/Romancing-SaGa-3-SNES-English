# Acorn · Returning companions and Pidona ruins

[29 screen pairs](../work/acorn/index.html#scenes) · [Evidence and hashes](../work/acorn/verified.json) · [Checks](../work/acorn/tests.log)

Use the private 8 MiB image or apply the IPS to unheadered Japanese v1.1. Reproduce with `python3 -B -m tools.acorn`. For fresh captures use `tools.ruins.capture` for Pecan and the candidate for each route.

## The shipwreck reunion

The SFC reads two different instructions across the same bytes at the start of 08C. On the regular path the first test skips into the second flag operand. That operand draws ギ before the leader’s name. With Katarina leading, the second test instead reaches 00ED across a name operand and the next glyph. That takes her to an unrelated conversation. The [archive decoder](../tools/event_overlaps.py) identifies both addresses.

Acorn keeps the tests for 37 and 31 and uses explicit branches to the greeting or 00ED. The latter still produces the same two English pages. All four flag combinations have a static check. The emulator covers Julian, Ellen, Thomas with a full party and Katarina. The regular path retains the party limit and both choices. Steam 53373 and 53392 have [two small corrections](editorial.md). Check the original context again during editing.

## Other events

| Scripts | Steam | Behavior |
| --- | --- | --- |
| 082 | 68409 | The Pidona pub uses a special window and a tail, both present in the source event. |
| 084, 087 | 53151, 53122, 53124, 53209, 53193, 53195 | At recruitment, Sarah recognizes Ellen as her sister. Honorifics and live names depend on the leader. The two self-recruitment slots have no Steam text. The original plain greeting covers both. |
| 099, 09A | 71096, 71132, 71134, 71163, 71165 | The first visit uses five variants. Both visits retain the rest decision. |
| 581 | 52933 | The defeat message after Alloces uses the three Steam pages. |
| 588 | 53020, 53048, 53057, 53060, 53063 | The empty chest has eight voices. All three inscription lines remain visible together. |
| 590 | 80701 | The full party reply to the hunter has eight voices. The original offer in 58C still leads to the same event. |

## Scope

The 22 pairs enter scripts in the opening room. The tests skip 1157 after Alloces and 1000 at the inn. They stop before recruitment, the overnight transition, the end of the inscription, the pub exit or the end of the defeat message where appropriate. All other branches reach the normal return. The pub capture waits 20 frames for the last letters to appear. The earlier five-frame capture missed two tiles. Only the test changed.

The 55 English screens cover all 25 new records, 11 choices and 64,840 exact text pixels. The static checks cover all 58 emitted variants and the speaker paths. In Phase 7 revisit the actual party roster, combat result, door and map transitions, inn recovery, and the shipwreck branches.
