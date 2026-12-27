# Impatiens · Business amounts and first contribution

[Comparison](../work/impatiens/index.html) · [Checks](../work/impatiens/verified.json) · [Tests](../work/impatiens/tests.log)

The [formatter](../asm/trade_money.asm) reads packed decimal pairs at C4:3C9A, after native rounding. It counts visible digits, inserts a comma every third place from the right and uses the same width during measurement and painting. Both live bid fields use contiguous 128-pixel strips with the original currency tile. Fourteen digits and four separators fit exactly. The currency icon stays in place.

[Assembly for the responses](../asm/trade_funds.asm) reuses the former fixed bid renderer at C4:3BB7. The funding menu dispatch at C4:5995 selects the player wording. C4:5B87 is own funding and C4:5D2E requests funds. The day routine keeps the first day and original cutoff and prefixes days 2–99. The quarter prefix now precedes the figure in a second reader. Reserve the 6C ranges in [the builder](../tools/trade_money.py), including the shared label entry at 20C0.

## Evidence and limits

The first fast renderer let a second rival bid through. In that trial the rival reached 151,516 before the funding decision. The revised code accounts for the original per-digit cost during a live update and the smaller cost during initialization. The [checks](../tools/impatiens.py) compare the render calls outside the former ten-thousand units, selection and balances on nine screens for each name. At 1920 and 2220 only the direct page scratch at 0A00 changes. The funding estimate at 2040 and both actual contributions match. The tests reject a changed bid.

An [additional fixture](../tests/mesen/trade_money.lua) substitutes amounts during measurement and display, restores them on return and stops after the Day 99 capture. It tests layout only. Extremely long bids can shift the animation schedule. These synthetic balances are excluded from gameplay comparisons. Real menu and bidding checks use the same Pidona entrance and controller schedule as Ageratum.

Verify own funds, rival notices, grouping on other panels and longer negotiations as those screens are translated. Neither the first funding request nor the display test covers a completed purchase. The 536-slot [Ageratum inventory](../work/ageratum/index.html) remains a snapshot. Six entries now have English pointers and Japanese magnitude fragments are bypassed in the two amount readers.
