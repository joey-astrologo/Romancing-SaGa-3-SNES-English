# Khalid’s six army commands

[Marjoram comparison](../work/oregano-menu/final/index.html) · [Parsley comparison](../work/rosemary/army/index.html) · [Verifier](../tools/oregano_menu.py) · [Tests](../tests/test_oregano_menu.py)

The first private cartridge is Marjoram `9d2c6468` with this one layer, SHA-256 `0276aff0911957372c3340e7d1fbc8290aae72616a9347b5d844368b36c1cee0`. Reapplying the same layer to Parsley `01f462ea` gives `1eacc735876f89bb83a375400065aa0431cde5e4bb54f98a6f8401c1621dfdae`.

## What remained visible

The sampled [shop](../work/marjoram/second/clue/edit/cold/t32841.png), [field menu](../work/marjoram/second/forest/1/party.png), [Equipment](../work/marjoram/second/forest/1/gear.png), [inventory](../work/marjoram/second/forest/1/bag.png) and [ordinary formations](../work/marjoram/second/formation/n6/trial/1380.png) already show English labels. This sample cannot establish complete coverage of other catalogs, actors or special modes. Japanese names deliberately imported from older saves remain valid. The mass battles still show three groups of Japanese text.

* The [goblin order list](../work/marjoram/second/routes/trial/goblins.png) and both choices [defending](../work/marjoram/second/routes/trial/defense.png) and [charging](../work/marjoram/second/routes/trial/charge.png) against Godwin show the same six rows. This layer handles these.
* The [formation prompt](../work/marjoram/second/routes/trial/formation.png) is Steam battle 58 at FD:C85D. It needs a separate two-line pass.
* The [learned strategy](../work/marjoram/second/routes/trial/victory.png) is the second page of battle 43 at FD:C6C9. Its live order token inserts Swift March, army_orders 27. Static text for a single unlock would mislabel other strategies.

## Wording and storage

All six use the exact verified local Steam `army_orders` entries. The SFC slot is an index into FD:52C0 with 12 bytes per entry. Each name occupies six native 16-pixel blocks. Bold keeps its established spacing. The maximum advance is 90 pixels. Right-side use counts have their own area.

| SFC slot | Steam ID | Japanese | English | Pixels |
| ---: | ---: | --- | --- | ---: |
| 12 | 2 | 前進攻撃 | Forward Attack | 84 |
| 6 | 14 | 全軍後退 | All Withdraw | 67 |
| 2 | 15 | 全軍防御 | All Guard | 50 |
| 4 | 3 | 全軍突撃 | All Charge | 56 |
| 5 | 13 | 全軍退却 | All Retreat | 60 |
| 44 | 8 | 指揮官突撃 | Command Charge | 90 |

C3:1C77 selects the order record. C3:0677 advances the source pointer before each call to C3:0F25. The new reader at C3:0F71–0F85 tests this post-read address and leaves the original glyph decoder, font and command data intact. The 36 exact positions in FD:5200–54FF select the six Bold rows. Every other position recomputes the existing 10-bit glyph offset. Other callers sharing these six sources may also draw the updated lettering. The evidence covers the two recorded battles.

The reader uses only original mirror bytes in 68:A800–BBFF. The 1,024 native offsets start at A800, the selector at B000, the helper at B600 and the new masks at B700. The bytes resembling references to 68:A800 and 68:B000 span unrelated compare, transfer, branch and pull instructions at C3:6BF7 and C4:0507, 3D77 and 5228 plus their remaining mirrors. The earlier data at 68:A400–A7BF stays intact.

## Timing and evidence

An initial faster lookup changed the first battle’s state. The final routine clears the same eight scratch bytes per loop using four word stores. The clock budget includes the original 380-clock font arithmetic, eight iterations and the 28 slower mask reads in the expansion bank. Normal, adjacent and translated paths have separate measured allowances. This is a nominal execution model plus a controller regression. It does not establish interrupt equivalence on every cartridge or hardware revision.

Two Snes9x replays start at power on, take identical controller inputs and reach Loanne on frame 51,630. The test checks 49,130 field records, 19,700 complete RAM digests, 17 identical screenshots and six rows on each of three changed screens. Every pixel outside the rows is unchanged. Highlight colors match the original blink phase. The extra per-frame capture compares all memory outside the two 192-byte strips at 7F:00BE and 7F:02DE and reconstructs both graphic bitplanes on every changed frame. The differences cover 32,562–34,014, 42,852–45,211 and 45,212–45,801 inclusive. This includes retained graphics after closing the menu.

The separate Marjoram Mesen regression covers 121 spell recordings including all 42 spell IDs and 57 casts. All 80 brightness logs match Marjoram, with 128,510 combat samples and 11,750 additional slot samples. The fixtures include assisted casts. This check belongs to the Marjoram overlay only.

Run `python3 -B -m unittest tests.test_oregano_menu` to recheck the recordings. For a fresh comparison use a new folder and the following calls.

```python
from tools import oregano_menu as o, chestnut_spells
base = o.marjoram.read()
trial = o.apply(base)
root = o.ROOT / 'new'
o.replay(root / 'pair', base, trial)
o.gallery(root / 'pair', base, trial)
chestnut_spells.capture(root / 'spells', trial, candidate=o.SHA, workers=2)
o.spells(root, trial)
```
