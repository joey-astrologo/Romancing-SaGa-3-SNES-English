# Field quantities and the Panacea description

[Quantities 1–99](../work/stack-digits/index.html) · [Shop pages](../work/shop-join/page/index.html) · [Inventory pages](../work/shop-join/field.html) · [Transfer measurements](../work/help-packet/results.json)

The shop and field now display Page on multi-page lists. A 19-item fixture covers three pages, moving forward and back, leaving the shop, walking and opening Inventory. The two trials check 2,341 and 2,941 frame samples respectively. The latter checks the interrupt line on 2,363 transfers. The single-digit page number and total keep their original placement around the slash.

## Compact counts

The approved high-resolution digits keep their original shapes and use 10 pixels between adjacent numerals. [The renderer](../asm/stack_digits.asm) preserves the existing shop branch at C5:6398. It checks the screen, graphics destination, row and quantity before selecting a two-cell field count. Other contexts, including values above 99, keep the original formatter. The table at 5E:1000 contains 100 pairs of 16-by-16 tiles. Each pair occupies 128 bytes. Separate rows use slots 35C–39B below the stat graphics.

The paired Mesen runs compare all 571 amounts against the expected digit masks. That includes 104 placements over 13 assisted bags, 19 after the shop and 448 during cursor movement. The final bag wraps from 99 to 1 to catch stale tens. The tile test includes zero separately. The other checks cover 60 equipment and inventory screenshots, 79 snapshots during use and cancellation and 2,001 frames returning to the field. Only the known animation poses are allowed to differ.

## Upload timing

Before and after the count change, opening the three-line Panacea description finished its map upload on line 0, just after the frame boundary. [The packet change](../asm/help_packet.asm) combines the description with the clearing writes. On 13 bag openings and one cursor move the upload now ends on line 252 of the preceding frame. The remaining observed uploads kept their previous scanlines. Two equipment transitions still extend through line 11 under forced blank on the reference and trial. This test does not establish timing for other menus.

Recheck the retained recordings with the following commands. Each tool also accepts `--capture` followed by a fresh directory.

```sh
python3 -B -m tools.stack_digits
python3 -B -m tools.help_packet
python3 -B -m unittest tests.test_stack_digits tests.test_shop_join
```
