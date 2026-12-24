# After Elm · shop, weapon and battle tests

[Comparison index](../work/shop-join/index.html) · [Verified run](../work/shop-join/verified.json) · [Shop screenshots](../work/shop-join/shop/index.html) · [Selling pages](../work/shop-join/page/index.html)

The [combined test](../tools/shop_join.py) rebuilds from the Elm lineage and uses Inventory as the heading for these checks. It combines the later Sinon dialogue, full field item descriptions, 38 weapon skill names, compact shop numbers and three battle items. The image hash starts with `c953c0a0`. The original Juniper ROM and IPS and the separate Elm hardware image retain their existing hashes.

## Evidence for this image

* The [shop test](shop-digits.md) repeated 52 screenshot pairs over 4,244 transfer samples. It checks all 548 amounts and every pixel outside the number changes. The separate 40-catalog sweep uses the compact number trial before merging the battle patch.
* The [mastery experiment](weapon-skill-audit.md) supplied the expected 97 panels. The joined image matches every label and saved panel state. Twenty-one samples differ in the walking animation. The test checks those poses against the known frame hashes.
* The [potion experiment](item-potions.md) supplied 25 settled command, action, targeting and return frames. These frames, the combat trace, actor records, text buffers and sampled Balm VRAM match the joined run. Other screenshots taken during animations can show a different pose. The checks do not establish identical animation frames throughout battle.
* Twelve independent boots cover four SRAM seeds on bsnes, bsnes2014 Accuracy and Snes9x. All 36 comparison screens and core summaries matched. The save tests covered nine writes, 27 reloads, 171 screens, an overwrite pair, six three-file restarts and six name imports. The custom Julian name ABC reached battle at frame 10,460.
* All 3,072 event lookups and 473,605 text position probes passed. The bank 53 check recorded 1,068 English selections. These statistics check routing rather than the number of translated passages.

## Additional trials

The shop Page experiment loads three 16-pixel cells into the existing graphics slots during the same blank as the Shop heading. The [three-page fixture](../tests/mesen/shop_exit.lua) opens a shop with 19 items and real controller input after the setup. It checks sale pages 1, 2 and 3, an offer and cancel, both reverse page turns, the buy list, return to the field, an eight-pixel walk and a fresh field menu. The 2,341 frame states, 19 party and bag snapshots, 67 number checks and seven heading comparisons passed. The Page patch preserved the scanline of all 1,703 sampled transfers. The field screenshot comparison excludes a six-by-seven-pixel torch animation.

The [two wider potion panels](item-wide-potions.md) and the Page experiments have separate Mesen checks. They are outside the three-core result above. Treat the regular field menu, other inventory modes, additional battle formations and physical hardware as separate testing targets.

## Reproduce

Use a fresh directory for each capture. Rechecking uses the verified component evidence alongside the joined recordings. The legacy save harness calls its second version elm. The hash in the joint report identifies the actual tested build.

```sh
python3 -B -m tools.shop_join --recheck work/shop-join
python3 -B -m tools.shop_join --capture work/shop-join-fresh
python3 -B -m tools.shop_page
python3 -B -m tools.shop_page --capture work/shop-pages-fresh
python3 -B -m unittest tests.test_shop_join
```

## Field inventory

The [three inventory pages](../work/shop-join/field.html) use a different copy of the same Japanese glyphs. A diagnostic tracked both copies. Editing the second atlas changed VRAM at byte 4320 hex but left the visible label unchanged. The [field patch](../asm/field_page.asm) replaces the first copy at byte 0320 hex on the field inventory path only. It reuses the same Page lettering as the shop.

All 2,941 field samples and 2,363 interrupt lines matched the preceding shop build. Across 24 screenshot pairs only the three page captions changed. The same 19 items returned from the shop and all three pages kept their counters. The separate 60-image equipment and inventory run and 2,001-frame exit test also passed. Recheck with `python3 -B -m tools.field_page`. Capture with `python3 -B -m tools.field_page --capture work/field-pages-fresh`.
