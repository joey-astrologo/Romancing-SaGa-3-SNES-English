# Ageratum · Business names and opening accounts

[Comparison, grid and searchable inventory](../work/ageratum/index.html) · [Evidence](../work/ageratum/verified.json) · [Tests](../work/ageratum/tests.log)

This private build starts Phase 4 from [Polyanthus](polyanthus.md). The shared [reader](../asm/trade_labels.asm) checks the caller and the original FD addresses at C4:39FB. C4:3AA8 supplies the unmodified message index. C4:3A89 still computes the 14-byte company address, including FF for empty cells. C4:3A6A selects towns from the original place table. The [builder](../tools/trade_firms.py) stores Bold data, directories and code in checked gaps in bank 6C. Reserve all ranges returned by its layout function. The [negotiation title](../asm/teak_president.asm) uses the existing keyboard, saved company setting and live name.

## Coverage

- All 203 company records have labels. Of these, 159 match the Steam company list, three use other Steam entries, nine are drafts and 32 are numbered placeholders. The 26 trading towns use the corresponding Steam place names.
- The new message directory contains 120 entries, including acquisition questions, accounts, bid options, route descriptions and industry labels. Earlier work covers the three initial choices, the opening prompt and 14 title settings. Another 18 entries have no bytes. The remaining 380 need classification by caller. One slot can represent a currency fragment, a label or an entire sentence.
- The board uses a spare tile from the amount field to fit the full forecast label. Rank precedes its number. The quarter starts with Q. The plural sentence uses Steam system 943 with the number inserted. Its singular variant reads “Operates in 1 town.” Review the new labels in the [editing list](editorial.md).

## Verification

The [Mesen script](../tests/mesen/trade_firms.lua) reuses the [Pidona fixture](business.md). Two runs per image follow the same buttons through the first request for funds. The wide run uses eight W’s and Conglomerate and substitutes one town on the board. Neither changes capital, company selection, bids or the contribution. The 23-page grid sweep changes the ID for the display load only. All 203 names and the four blank cells match the expected foreground exactly.

The first menu draft printed too fast. The rival placed an extra bid before the funding menu. Pacing the static command draws and long company title restored both control outcomes. Capital remains 100,000, the fee 20,400, the rival bid 141,688 and the funding estimate 86,000. Julian receives 83,076 and the longer name receives 92,532 on both builds. At the board, Buy highlight and initial bid, direct page 0A00 is scratch. The [test](../tools/trade_firms_check.py) pins its specific differences, checks the full estimate during funding and compares all other recorded fields. Individual redraws can shift by a few frames.

The market and forecast captions, Japanese monetary units, contribution line, other menus and later bidding are still pending. The two replays do not cover unlocking trade normally, completing a purchase, saving or all uses of the new shared labels.

Run `python3 -B -m tools.ageratum` to rebuild and verify the pair. The captures use `tools.trade_firms.capture(cart, mode)` with normal and wide on each build and grid on the new image.
