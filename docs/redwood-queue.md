# Skills with a busy secondary queue

[Ordinary and assisted captures](../work/redwood-queue/retry/index.html) · [Measurements](../work/redwood-queue/retry/results.json)

The Skills repair on Redwood `b031393c` checks whether the secondary transfer queue is empty at 5D:A200. In the observed two-person routes, the original queue address is 00FF. Both Souffle after Equipment and Katarina entering directly had an available queue. The six-member Skills replay also completed its transfer.

To exercise a busy request, the [diagnostic](../tests/mesen/redwood_queue.lua) puts a two-byte job into the secondary queue just before that check. It copies the two bytes already at VRAM 7760 through the standard 7E:372C transfer. Both paired images execute this job exactly once. With that forced request on Redwood, Skills skips the refresh. Five category labels remain damaged after Equipment. Direct entry still shows all labels since no previous transfer disturbed them.

The private [retry](../tools/redwood_queue.py) redirects only the busy branch operand at 5D:A206 to a twenty-byte helper in 5D:A21D–A230. It selects Skills, waits for one native menu interrupt, then tests the queue once more. It leaves the menu tick flag set for the normal synchronization. An earlier experiment consumed the tick and delayed game state by a frame. With the retained tick, all 2,681 recorded state samples and 46 party snapshots match for each pair. The extra upload restores all labels while preserving original jobs. An occupied queue after the second check still skips the transfer.

**Keep this experimental.** The conditional image `5172490f` returns the display on scanline 260 at clocks 1334 and 1328 on the forced routes. The ordinary route resumes on line 255 and matches Redwood. The reduced timing margin in the forced tests, the small synthetic job size and lack of an observed natural collision make this insufficient for integration. The separate Formation work starts on the original repaired Redwood image.

Recheck with `python3 -B -m unittest tests.test_redwood_queue`. To record new samples in a fresh directory, call `tools.redwood_queue.replay(root)` then `tools.redwood_queue.gallery(root)`.
