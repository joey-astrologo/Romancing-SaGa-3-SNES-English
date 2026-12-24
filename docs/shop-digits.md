# Compact shop numbers

[Compare purchases and sales](../work/shop-digits/paired/index.html) · [All catalogs](../work/shop-digits/atlas/index.html) · [Transaction results](../work/shop-digits/paired/results.json) · [Tests](../tests/test_shop_digits.py)

The private trial takes the [mastery build](weapon-skill-audit.md) and gives prices, totals, quantities, stock, equipped counts and the wallet ten-pixel digit spacing. The currency sign, stat preview and rightmost digit remain in place. The numerals use the same source glyphs as the equipment screen. Inventory is the heading in the test fixture. The two heading choices remain open.

## How it works

The [builder](../tools/shop_digits.py) checks the original catalog and price tables. It generates separate buy and sell pointers for all 256 IDs. Each distinct amount uses three 16-pixel cells. The sentinel retains the original path. The [shop code](../asm/shop_digits.asm) reserves separate graphics for the two lists and uses the original row order and palette. Price calculation, input processing, inventory rules, the wallet limit and overflow into the bank remain in the game’s own routines.

The shop can write a high pair over the first of five lower digits. The new formatter reads both packets, clears the redundant cell and places up to six digits in four cells. A partial digit appeared twice in a rejected trial at 29,994. The original cursor also covers two pixels of the tens digit at quantities 30 and 31. The compact quantity leaves room for the hand. Both cases have explicit regression checks.

The first combined price upload ended on scanlines 1 and 0 of the next frame. The final version transfers the catalog graphics on the second pass when fewer map cells compete for time. It keeps the existing frame waits. In the four transaction routes the last sampled transfer ended by line 256. Ten catalog runs reached line 259 while loading the initial item preview, at the same point in both images.

## Evidence and limits

- Eight cold starts in Mesen compare four assisted shop visits on each image. Inputs select a quote, change quantity, cancel, reopen, purchase, attempt an unaffordable purchase and sell. The bulk route starts with 99 shields and sends 30 consecutive increases twelve frames apart. Every step from 1 through 31 has a screenshot.
- All 4,244 paired interrupt samples match on frame, wallet, bank and first item count. The 52 screen pairs contain 548 checked amounts per side. Every pixel outside the original and new digit masks matches. The 31-shield transaction credits 154,969. With 100 on hand beforehand, the game retains 10,000 and banks 145,069.
- Two more cold starts each create their own checkpoint before opening the menu. The test supplies each catalog index and unlocks stock for indices 32 through 39. All 40 paired menus, 298 displayed prices, 40 balances and 7,880 transfer samples per image passed. Several records repeat.
- These are assisted entries. They do not establish when each shop becomes available during play. Additional selling pages, returning to the field, equipment comparisons, natural shop entry and physical console testing remain open.

## Reproduction

Use a fresh directory with each capture command. Rechecking reads the existing evidence and regenerates its HTML.

```sh
python3 -B -m tools.shop_digits --recheck work/shop-digits/paired
python3 -B -m tools.shop_digits --catalogs --recheck work/shop-digits/atlas
python3 -B -m tools.shop_digits --capture work/shop-digits/transactions-fresh
python3 -B -m tools.shop_digits --catalogs --capture work/shop-digits/catalogs-fresh
python3 -B -m unittest tests.test_shop_digits
```
