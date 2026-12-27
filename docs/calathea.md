# Calathea · Information screens and funding

[Gallery and searchable directory](../work/calathea/index.html) · [Evidence](../work/calathea/verified.json) · [Tests](../work/calathea/tests.log)

This private image builds on Impatiens. [The builder](../tools/trade_panels.py) installs 253 previously empty English pointers and a separate live rendering of Steam system 1311. It checks six ordered data sets against their Japanese counterparts. Each unresolved bracketed glyph represents one character. Empty skills 90 and 112 remain empty. Steam action 42 belongs elsewhere. The other entries comprise 39 system labels and 13 local or assembled fragments. See [editing](editorial.md) for wording decisions.

The directory now has 379 English pointers. A further 19 slots use earlier or context-specific handling, including the fourteen company settings, three opening choices and two questions. Eighteen source slots are empty. Of the remaining 120, six are unit or classifier records whose callers need review. Some other slots are developer placeholders. These counts do not establish that every caller, company name or message has received final review.

## Drawing

The information menu uses five, five and six 16-pixel cells in each row. The [column routine](../asm/trade_columns.asm) rearranges the existing heading tiles before the transfer at C4:991C. The acquisition list uses the previous masked rows. Only company records get the company adjustment. The group picker has its own first row adjustment. The hand moves clear of labels and the star column without touching the selection index. The [helper](../asm/trade_panels.asm) fits into the tail of the old fixed bid routine. It splits the Iskar description onto the second line and adds the group request prefix. The ranking title reuses the live name and company suffix. Two return paths at C4:B921 and C4:BAA2 now use the same question as the initial partner menu. Keep all bank 6C ranges in the builder reserved.

## Checks

[The fixture](../tests/mesen/trade_panels.lua) reuses the assisted Pidona entrance. The paired runs cover 77 screen samples, including two runs with skills or groups enabled. Setting the list count alone failed because the game rebuilds that list when opening it. Both final images read the same learned flags. A separate image-only trial shows the wide ranking title, the longest town help and its subsequent clear, and the widest industry description.

[The checks](../tools/trade_panels_check.py) compare selection, balances, screen order, text calls, 125 rendered labels and selected numbers. At tick 2460 both new funding paths are one coin increment ahead. The tests pin both samples and require the original settled totals, 601,056 for the group and 40,800 from capital. The rival finishes at 151,516 and 161,059 respectively. These routes use different buttons from the basic funding request. An extra empty message 125 occurs at the end of the group replay. The ordinary and eight-W requests still agree on every sampled field with Impatiens. The earlier 203-company grid also passes.

This covers the menu paths and the first contributions. It does not verify a completed purchase, later results, natural unlocks or the remainder of the negotiation script. The group, item and skill descriptions share their readers with other screens. Check those uses when reaching them.
