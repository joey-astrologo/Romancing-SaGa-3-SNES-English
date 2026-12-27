# Asphodel · Negotiations and properties

[Paired captures and directory](../work/asphodel/index.html) · [Evidence](../work/asphodel/verified.json) · [Tests](../work/asphodel/tests.log)

## How the messages work

The [compiler](../tools/trade_actions.py) pairs the two sides of the EF:1ED0 action table with Steam trade_events. The 73 source IDs reduce to 68 combinations of side and sentence, including three immunity responses. The [renderer](../asm/trade_actions.asm) reads the original phrase index and identifies the side by the left or right text call. It draws English fragments and asks the game for the live hero, player company, property, parent and skill in Steam order. It uses the existing C4:3E01 measurement pass. The rival funding handler at C4:4C09 has side effects. It stays intact, including the existing treatment of trade_events 79. All bank 6C ranges in tools.trade_actions.layout remain reserved.

The original fixed export stopped at 203. The lookup for property owners at C4:2BF4 can also return 216, 243, 248 and 249. The [extended directory](../tools/trade_owners.py) covers the remaining 52 fixed names through FD:4C31. FF is blank and the next region begins at FD:4C40. The historical source database and earlier snapshots retain their original 203 entries. Use the combined inventory in tools.trade_actions_check for subsequent builds.

## Evidence and scope

Two paired Mesen routes use the assisted Pidona entrance. Smile enables the game's named skills. All 25 samples match capital, selection, price, fees and both bids. Only scratch byte 0A01 differs at three Smile samples. The capital replay matches even the scratch data. Neither replay completes the purchase.

The [message sweep](../tests/mesen/trade_actions.lua) rewinds the first rival announcement. It selects the drawing side and phrase, supplies eight W’s and Conglomerate, and substitutes Messana-Bent Farms with Huang Products as its owner. Three extra cases set immunity or pending flags and exercise the actual reaction dispatch. The [grid sweep](../tests/mesen/trade_firms.lua) supplies 255 IDs and six blanks over 29 pages. The first pass caught a one-scanline shift after slot 202. Both the reader and row mask now use the full table. Every cell and every message passed the pixel comparison. These are display tests. The late-game owners, action effects, delayed messages, natural progression and the availability of numbered slots still need playthrough review.

Run `python3 -B -m tools.asphodel` to verify and rebuild the private pair. For fresh captures in new directories, use tools.trade_actions.capture with owners, matrix, capital and smile. The parent capital route reuses Calathea's recording. The parent Smile route uses the same learned flags.
