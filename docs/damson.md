# Damson · Robin, the Minstrel and Tatyana

[45 paired captures](../work/damson/index.html#scenes) · [Measurements](../work/damson/verified.json) · [Layout tests](../work/damson/layout.log) · [Shared tests](../work/damson/shared.log)

## Dismissal branches

The earlier scan only looked at scripts with replacement selectors. It missed native callers of B32. The original event archive contains 16 references to B32. Myules already tests the ally ID and supplies Robin and the Minstrel with English replies. Fourteen other scripts called B32 directly. The fifteenth, 6F9, reached it via 49E. All fifteen now apply the same two tests as Myules before opening the window. The common dismissal list, actual removals and B32 stay untouched. The old Japanese bytes for Robin and the Minstrel are behind the new tests in every identified caller.

The [compiler](../tools/damson_pub.py) checks Steam 16132, 16139 and 16146 against the Japanese bytes. These records were already counted at Myules. Fifteen more scripts now contain English. Their bodies and lookahead bytes are allocated in bank 46 by the existing field allocator. Recalculate the free ranges before the next insertion.

The first trial let the outline wrap around the screen. The final positions use three additional tiles on either side where space permits. Bottom pointers grow the window upward. Both long replies preserve the original pointer tip and gain 48 pixels in width and 16 in height. Reading times match the [approved Myules version](rosemary-pub-party.md).

Each [Snes9x replay](../tools/damson_run.py) restores a Myules checkpoint, changes the companion when required and runs the party selection. Immediately after B31 it restores that moment for each town and supplies the address of the local dismissal test. The game selects the event and plays its original closing and movement commands. All 9,960 paired frames agree on buttons, player position, random cursor and party data. Robin’s longer reply adds 104–105 frames before control returns, the Minstrel’s 69–70 and Tatyana’s 3. The 6F9 call through 49E takes an extra frame on the original. The visible intervals are 134, 101 and 39 frames respectively. The checks sample the boundaries of these intervals, all 19,620 foreground pixels and the window outlines. Check the backgrounds and character positions on the actual maps during final playtesting.

## Which numbered events have speakers?

The [map audit](../tools/field_inventory.py) compares all 662 distinct map records on the original and English cartridges. Of 2,699 nonzero interactions, 910 point to 488 distinct field event IDs. Another 1,485 invoke other handlers. The remaining 304 use command 20, outside the field dispatch table. At C0:4AA6 the game swaps the interaction bytes. C0:AB3F passes the command pair to the queue. C0:B04F dispatches command bytes 00–0B to the field handler. For example, 1803 and 198F are separate operations from field events 803 and 98F.

Four actor entries in Sinon map 068 reference numbered scripts. The [Mesen fixture](../tests/mesen/sinon_actors.lua) loads this map in place of Julian’s first map and queues the actual actor words. The game displays [007](../work/field-audit/f3169b9b/numbers/1513.png), [008](../work/field-audit/f3169b9b/numbers/1563.png) and [009](../work/field-audit/f3169b9b/numbers/1613.png) [twice](../work/field-audit/f3169b9b/numbers/1663.png). The original digits remain. On two comparisons the candle above the window flickered differently. The test checks all lettering and the whole image outside the candle. This assisted test does not establish a route to the tavern through ordinary play.

No other entries in the 784 numbered scripts or nine irregular triples were found in the actor list. No direct script call to any of the 793 was found in either the original event archive or the replacement scan. Keep indirect dispatch and possible debug paths open. The 54 original empty slots used by the replacement directory have no original direct call or actor reference.
