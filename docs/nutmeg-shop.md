# Nutmeg with compact shop stats

[Paired gallery](../work/nutmeg-shop/index.html) · [Shop crops](../work/nutmeg-shop/shop/index.html) · [Results](../work/nutmeg-shop/results.json)

Nutmeg `29177d3b` plus [the shop overlay](cinnamon-shop.md) yields `e72febeb4c41c0e6e66009a6f8221a7fd88aa4678046f2a2c16f0c32953f1d8e`. Applying [Settings](cinnamon-menus.md) last to the corresponding no-Settings image `0879a1e1` produces the same bytes. Both controls retain the other work in Nutmeg.

* Three assisted shop pairs match 10,983 state samples and 93 snapshots, including the full reconstructed VRAM, sprites, palette, funds and item stacks. All 60 fields show the expected glyphs and right edges. Each of the 37 preview transfers finishes by scanline 242. Buying a Broadsword and selling a Dragon Scale Coat leaves 6,499 aurums.
* The three Settings pairs match 8,043 state samples, 138 VRAM snapshots, 23 redraws and 161 visible labels. The test restores the initial choices, keeps Mono and Fast in the same session, and checks the handoff to Equipment. Brightness writes preserve frames and scanlines, with a maximum change of 14 master clocks.

Run `python3 -B -m unittest tests.test_nutmeg_shop` to verify these recordings. For new captures use `from tools import nutmeg_shop as t`, then `t.replay(path)` and `t.gallery(path)` with a fresh directory. These tests cover Mesen and the specific input routes above. The forge message experiment is independent of this cartridge.
