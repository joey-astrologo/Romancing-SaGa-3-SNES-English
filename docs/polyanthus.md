# Polyanthus · Phase 3 playtest

[Before and after](../work/polyanthus/index.html) · [Checks](../work/polyanthus/verified.json) · [Retained tests](../work/polyanthus/retained.log) · [Additional tests](../work/polyanthus/tests.log) · [Pace](../work/cumin/progress.html#pace)

The [inventory](../tools/battle_inventory.py) accounts for all 70 slots in FD:9800. Four are empty. Commands, complete English phrases, combined particles, names and embedded events use separate readers. The Japanese source records remain intact. Checks cover [enemy names](cornflower.md), [titles](buttercup.md), [commands](snapdragon.md), [speech and rewards](nasturtium.md), [growth and mastery](honeysuckle.md), [events](gladiolus.md), [Commander Mode](camellia.md) and [popup graphics](combat-art.md). Foe and move numbers for placeholder entries remain in the editing list.

The 255 army slots include 153 messages with wording, 15 control records and 87 numbered placeholders. [The army review](heliotrope.md) includes all 153. Keep the separate number check for 36. There are 27 named formations and 45 named orders plus four reserved slots. [Battle Prep](forsythia.md) has 60 verified help entries and four numbered labels. The new build preserves those readers and their data. The earlier assisted checks and normal controls remain separate evidence.

## Zweig tournament

The [compiler](../tools/battle_streak.py) and [reader](../asm/battle_streak.asm) use the winning fighter, current streak and original choice between 26 and 27. Steam system 920 and 921 supply the text. The image adds the reader and text at 60:A820–AD5F plus four local writes in C2:D053–D0B2. Keep this space reserved. The victory scripts, number comparison, input waits and troop totals stay in place.

The [Mesen fixture](../tests/mesen/battle_streak.lua) redirects a post-fight display to the result in test images only. All 18 cases matched the expected pixels. No other part of the sampled display buffer changed. At return, seven cases differ by one tick at F30D and 0914, exactly opposite the one-frame difference in draw completion. They all return at frame 11222 with matching battle, party and streak data. The ordinary forest Defend checkpoint matches all three actions and ten consecutive combat states across 1,500 samples, including the four-frame shift already observed in [Buttercup](buttercup.md).

This closes implementation for the known Phase 3 inventory. No complete tournament, army campaign or hardware replay was required for this checkpoint. Confirm natural appearances and review numbered slots, timing and wording in Phase 7. Overworld events surrounding battles remain Phase 5 work.

Run `python3 -B -m tools.polyanthus` to rebuild and verify the private pair. Reproduce the assisted evidence with `battle_streak.capture` on both parent and candidate, and the ordinary checkpoint with `battle_moves.forest` on the candidate. Run `python3 -B -m unittest tests.test_battle_streak` for the new checks.
