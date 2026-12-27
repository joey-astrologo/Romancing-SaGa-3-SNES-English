# Wisteria · Quarterly results and trade news

[Comparison and searchable inventory](../work/wisteria/index.html) · [Evidence](../work/wisteria/verified.json) · [Tests](../work/wisteria/tests.log)

The [builder](../tools/trade_results.py) uses Asphodel as its parent. It covers 48 directory entries, including replacements for the first group request and the acquisition heading. The [helper routines](../asm/trade_results.asm) occupy the former digit loop between the Impatiens jump at C4:3C9A and its return at C4:3D09. Reserve all bank 6C ranges in the builder. Slots 347 through 351 split before Pidona or Dophore. C4:22D3 starts the second line at pen 0300. The five tail pointers start at 6C:9160. The sale prefix starts at 6C:9180.

The acquisition popup uses double-width tiles. It now reads the English property directory at 6C:5820. The learned skill follows the heading on the next row with a full stop. The results panel reuses the live bidding title and the board's town count. Its rank has no Japanese suffix. The original coin, quarter, pricing, ranking and ownership routines remain in place.

## What the replays establish

All [four fixtures](../tests/mesen/trade_results.lua) begin from the assisted Pidona event. The first two use the group request and set a win flag after funding settles. Natural wins and losses remain for playtesting.

- Purchase has 27 samples. The fee is 20,400, the ending bids are 601,056 and 151,516, and Pidona Fisheries becomes the fifth property. The quarter ends with 439,942 and rank 38 on both builds.
- News has 66 samples. It enables Advocate Justice, one new partner property, one loss, a league size of 12 and all 20 cases in the EF:0A00 news table. Both copies end with 541,830 and rank 39. The two replay types reach the calculation at different times. Compare each with its own parent recording.
- Partners supplies three property IDs, opens the list and backs out. Six state samples and all render IDs agree.
- Funding substitutes banners and the largest 14-digit sale. This checks pixels only.

At tick 2460, the shorter group request advances the visible transfer from 274,197 to 287,254. The transfer settles at the same 601,056 by tick 2520. The checks compare selection, price, capital and both bids. The estimate field is direct-page scratch after the auction. [The checks](../tools/trade_results_check.py) also compare letters, amount pixels, popup rows and the cleared lower news line. The partner warning and some advice and milestone variants have source and width checks only.

Run `python3 -B -m tools.wisteria` to reverify and publish. Fresh captures use tools.trade_results.capture on both images for purchase, news, funding and partners. Use empty capture folders to preserve the previous evidence.
