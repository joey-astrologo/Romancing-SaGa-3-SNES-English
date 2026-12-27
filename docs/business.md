# Pidona Fisheries

[The Ageratum build](ageratum.md) supersedes the earlier width trials and opening screen below. See the [company inventory](../work/ageratum/index.html) for the current labels. The Japanese amounts remain under review.

The Japanese Super Famicom game draws ピドナ水産 from company **89** at file offset `3D431E`. The matching Japanese entry in the remaster is `companies` ID **90**, paired with **Pidona Fisheries**. The company picker, the confirmation screen and the first negotiation all request that name. The older English patch displays “Pidona water prod”.

## Replay

From the project root, rebuild the private database and inspect the name pair. The first regression command adds a Japanese business replay to the normal suite. The second adds the two optional fan ROMs and the other gallery cases.

```sh
python3 -m tools.build
python3 -m tools.review --company 89
python3 -m tools.regression --business
python3 -m tools.regression --dialogue --battle --cores --references --jobs 3
```

Open `mesen-business/trace.tsv` in the reported run directory. For the annotated gallery, follow [the gallery instructions](regression.md#local-gallery).

The [Mesen fixture](../tests/mesen/business.lua) starts Julian from the reset snapshot. It redirects the first request for event `846` to `ACB` in work RAM and sets story flag `DC` to 1 in the high nibble of `7E:F4D8`. The low nibble is preserved. On Japanese Rev 1, event `ACB` starts at file offset `3CAD47`. The game requests setup event `AE2` and reaches `C4:0000` with town `0A` and phase 1 at `7E:1315–1316`. The replay uses controller input from there. It never writes the company, cash, bids or result. This covers the interface in isolation. Unlocking it through ordinary play remains untested.

## What changes on screen

| Japanese frame | Action or observation | Check |
|---|---|---|
| 1200 → 1260 | Move right from See Info to Buy Business | Highlight moves to the second option. Capital stays at 100,000. |
| 1380 | Open the company list | Slot 87, Messana Winery, fee 204,000 |
| 1500 | Move right | Slot 88, Messana Sugar, fee 10,400 |
| 1620 | Move right | Slot 89, Pidona Fisheries, fee 20,400, listed value 204,000, forecast 80,000 |
| 1680 | Select the company | The confirmation defaults to Yes and draws description 376. |
| 1920 | Confirm and advance | Pidona Fisheries bids 141,688. Julian has bid zero. |
| 2040 | Request Funds | The cursor points to Hans Trading, slot 86, with an estimate of 86,000. |
| 2220 | Confirm Hans Trading | Julian’s side rises to 83,076. The rival stays at 141,688. Capital remains 100,000. |

The replay stops during bidding. A completed purchase, fee deduction, ownership change and subsequent save still need tests.

## Text and numbers

[The verifier](../tools/business.py) pairs every observed dispatch with the address and length at the shared renderer. For Japanese Rev 1 and English v0.30 the company reader at `C4:3A89` uses the low byte of A. A name starts at `FD:3E40 + 14 × slot`. The funding list also passes `FF` for unused positions. That value is outside the 203 named slots. The message reader at `C4:3AA8` uses two consecutive little-endian words at `FD:7800 + 2 × slot` relative to `FD:7D00`. At `C4:39FB`, A holds the starting offset, the low byte of X is the bank and the high byte is the byte count.

| SFC business slot | Remaster candidate | Evidence |
|---|---|---|
| 13, 14, 15 | system 960, 961, 962 | See Info, Buy Business, Partners & More. Slot 14 also matches 996, Acquisition. The surrounding options favor 961. |
| 293 | system 1310 | The SFC supplies the president’s name separately. Keep the player name variable. |
| 308, 310 | system 1312, 1019 | Acquisition question and fee label on the picker |
| 309, 311, 312 | system 1020, 1018, 1017 | Confirmation, Yes, No. The short answers recur elsewhere. |
| 376 | trade_routes 21–25 and 27–30 | All nine matches say “A local and trustworthy company.” The trace identifies the SFC record without choosing a remaster route. |
| 4, 8 | system 1086, 1090 | Bid and Request Funds |
| 69 | system 1330 or 1334, trade_events 79 | The SFC appends a suffix to a number. Receiving funds, spending capital and reporting a rival bid need different English sentences. Hans Trading’s contribution favors 1330. |

The screen checks support 11 new glyph mappings in [the decoder](../tools/sfc.py). These include 情 and 報 in See Info, 件 in Buy Business, and 求 in Request Funds. All business records still round-trip byte for byte, including unknown glyph escapes.

The trace records capital at `7E:FA8B`, the list cursor at `7E:0A26`, company at `7E:0B01` and a binary value at `7E:0B06`. Treat the last field cautiously. For the winery it reads 2,060,000 while the screen shows 2,040,000. The fee at `7E:0B0C`, rival and player bids at `7E:AA47` and `7E:AAA2`, and funding estimate at `7E:0A00` use packed decimal in these windows. For example, fee bytes `00 04 02 00` mean 20,400. Japanese displays this as 2万400. Test full decimal digits with thousands separators when fitting English labels. The old patch retains the ten-thousand grouping with a small m, which can be mistaken for millions.

## English spacing

The [Mode 5 preview](../work/high-res-font.html) uses the selected Bold font at its original width on the left. The wider sample on the right was a comparison only. In the company picker, each of the three columns has eight 16-pixel cells for the name and two cells of separation. The text budget is 128 horizontal pixels. The first command on the business board has five cells, or 80 pixels. The selected palette changes at the next command.

The [width test](../tests/test_business.py) measures the original Bold ink without the dialogue outline. The playable font covered 60 of 159 aligned names. With [expanded Bold](batch.md#expanded-bold), all 159 fit at the original spacing. The widest, Messana-Bent Farms, uses 110 of 128 pixels. Sinon Gold Exchange and Settlers Association each use 107. “See Info” uses 44 of its 80 pixels. The other 44 SFC company slots still lack a confirmed English name.

[Browse the company names](../work/alphabet-review.html#companies) in descending width order. The preview draws unoutlined Bold pixels at Mode 5 proportions. Expand the list to search by slot or name. These are layout measurements and simulated fields. The English interface still needs an in-game check.

The exported game still shows Japanese here. Check all labels together with the moving cursor, selection colors, full decimal amounts and longest substitutions when the English interface is implemented.

## Fan ROM comparisons

The English and Spanish runs select the same company, fee and opening bids. The English run raises 92,532. In the Spanish run another rival bid increases the opposing amount to 151,516 before the funding list appears. The replay advances once more, checks the list at frame 2220 and records 93,208 raised at frame 2340. These amounts belong to these specific replays. They do not establish a change to the game’s rules.

Spanish v1.0 uses different readers at `C4:3A1B` and `C4:3A2F` and a common routine at `C4:3998`. Its company pointers start at `ED:EC40`, message pointers at `FD:5D99`. Company 89 reaches `FD:2FEB`. The text is garbled in this isolated Mesen setup, including a repeat from a cold start. Ordinary opening dialogue was legible. Check a normal route into the minigame before drawing conclusions about the patch. The suite checks the Spanish dispatches and state and saves diagnostic PNGs without treating their pixels as correct.

## First live name trial

[Company headings and 19 name cases](../work/teak-trade/names/index.html) compare the proposed prompt with Gentian. The isolated image is 3e0841f4. Steam system 1310 supplies the sentence, including the comma after the president’s name. Slot 175 uses “Company” from the ending of Steam company 57. The two live names retain the keyboard bytes. The trial covers four different gap widths.

C4:C2C9 reaches the question at 6C:AB00. C4:7D90 and C4:C3C5 reach the header and asset row at 6C:B900 and 6C:B940. This experiment covers the Company suffix only. The other suffixes, negotiation screens and alternate company menus still need tests. This version remains a separate trial. Default Julian, typed Julian and all seven other stock names use five pixels between words. In the stress test eight W’s need two-pixel spaces to preserve the wording. The labels keep the original Bold shapes throughout. The $F300 name substitution runs only in the fixture.

The [tests](../tests/test_teak_names.py) check the three lines pixel by pixel, company data, fees, amounts and the original dispatch times for the unaffected messages in the acquisition fixture. All nine screens agree outside the translated areas and the existing animation exclusions. The initial prompt trial was held after the first stock record underflowed its index. The corrected branch stops at the start of the table. The full space is also checked at compile time.

## All fourteen business titles

[Compare the fourteen SFC company endings](../work/teak-trade/suffix/789769e8/index.html#titles) and [the combined build](../work/cherimoya/00475eb3/trade/index.html). This supersedes the single-ending experiment. The current saved setting comes from the low nibble of FA94. C4:BDD0 offers settings 0 through 13. The fixtures set just that nibble and, for custom names, the eight player bytes. They do not test the company setup screen.

The title begins at or after column 17 to keep the shared blank tile clear. An earlier trial with eight W’s and Conglomerate left stray ink elsewhere on the board. [The regression](../tests/test_teak_suffix.py) rejects that capture and checks both name variants for each setting. The title code and lookup table use 6C:B900–BCFF. Keep all endings open for final wording review against the SFC labels in slots 173–186. Steam does not provide a complete corresponding list in the local business tables.
