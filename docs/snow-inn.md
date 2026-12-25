# Pidona · One guest at the inn

[Three versions of the same visit](../work/snow-inn/index.html) · [Measurements](../work/snow-inn/results.json) · [Python](../tools/snow_inn.py) · [Reader](../asm/snow_inn.asm) · [Tests](../tests/test_snow_inn.py)

## Where the singular occurs

The [editorial question](editorial.md) about Steam 40257 has a natural example. Thomas can reach the special three-choice offer alone. In the [recorded visit](../work/thomas-pidona/clend/t166889.png), his player name is Luna. He has 2,640 aurums, one party member, story byte 0C at 7E:F483 and Pidona progress 42 at 7E:F4C5. The selected option is **Make it free.** After that response, progress becomes 43 and control returns upstairs with 2,640 aurums. The ordinary charge is quoted before all three options.

| Version | One-guest sentence | SHA-256 prefix |
| --- | --- | --- |
| Snow control | It'll be 1 aurums for the 1 of you. | 5fa6fbe6 |
| A · Price only | It'll be 1 aurum for the 1 of you. | a14d7d69 |
| B · Price and guest | It'll be 1 aurum for you. | 6b2bee3d |

I recommend B. It avoids referring to a lone visitor as “the 1 of you.” The greeting, plural offer, punctuation, three choices and response use the same [Steam lines](pidona-rooms.md), 40257, 40275, 40277, 40279 and 40928. Both alternatives are private experiments.

The [ordinary inn](inn-dialogue.md) follows 882, which has 18 known callers. Steam 41002 uses **Guests:** and **Aurums:** as labels. They stay the same for one traveler. The live checks here cover ordinary Myules and ordinary Pidona. Other callers were not played.

## Why 11 is only a test

In [Pidona's quest](pidona-clue.md), 86B at FC:394B executes 40 13 01, setting the rate in 7E:EF13 to 1. It calls 881. At FC:4209 the script loads F319 into EF10–11, reads the party count at 7E:F319 into EF12 and sets EF11 to the digit prefix 23. At FC:4214, 4F 23 13 12 00 multiplies the rate and count into EF00–01. The native handlers at C0:2226, C0:223C, C0:3663 and C0:2969 still perform those operations. One guest therefore always gets a quote of 1 on this path. The [11-aurum example](../work/snow-inn/guest/11-1/choice.png) deliberately replaces the computed value. Extra digits still use the inherited 16-pixel step. The synthetic 101 example also scrolls the last greeting line out of the window. Neither demands a change to the reachable Pidona offer.

## Implementation and checks

The continuation in 5A:EC00 reads an already formatted price. Only an exact two-byte 23 01 in the number buffer selects **aurum**. It waits for the final digit and checks the buffer length, so 10, 11, 21 and 101 all take the plural. The B path also tests EF11–12 for a single guest and rechecks the formatted guest buffer before drawing the second half of “you.” The original price and guest commands both execute. Two blank blocks and a short jump take the remaining interpreter steps before the original wait. The 87E invitation moves intact. The cost calculation, payment, quest state and control paths stay in the original game.

The checked script and reply occupy 53:3000–31A2 for A or 53:3000–31DD for B. Both update the two selector records, their dedicated marker bits, the 86C limit at 5D:E60C and the local digit dispatch at 5D:E61F. A adds 71 reader bytes. B adds 150 and a 64-byte mask at 5A:ED00. Each version checks the prior script, digit reader, routing and stock mirrors. A direct-reference scan covers the reserved extensions. Mesen rechecks 3,072 event slots and 229,379 marker samples per version.

Snes9x replays 17 cases and 24,896 frames per image. The Thomas control restores the saved state at 165,069 and matches every recorded row through 167,699. The offer, chosen option, invitation and return use the original controller inputs. The side-by-side captures are at 166,889 and control returns at 167,625. The two edits preserve the per-frame event, map, position, active state, call depth, live digits, RNG trace, party digest, player name and inputs. The interpreter addresses change with the new script and full WRAM changes while drawing. The comparisons check the changed lettering against an independent Bold rendering, neighboring pixels, all other captures and party and quest snapshots.

Nine additional cases resume just before the quote and override only the price and count operands. These include mismatched amounts to distinguish the two live values. The separate two-person Pidona cases replay the ordinary stay, short wallet, free stay, paid stay, Leave and an assisted quote followed by cancellation. They use the established [counter fixtures](pidona-rooms.md). All two-person captures match exactly. The ordinary Myules one-aurum case sets the wallet to one and checks the original labels and full trace.

Run `python3 -B -m unittest discover -s tests -p test_snow_inn.py` to check the recorded evidence. To regenerate in a separate directory with the local checkpoints available, use the following commands.

```python
from tools import snow_inn as s
folder = s.ROOT / "repeat"
s.replay(folder)
s.report(folder)
```

Use `s.apply(s.base(), personal=True)` for B or `personal=False` for A. Neither function writes to a build directory.
