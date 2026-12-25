# Sycamore menu digits

[Compare Funds in Mesen](../work/sycamore-digits/index.html) · [Sycamore](sycamore.md) · [Approved spacing](../work/birch-number-spacing.html) · [Review entries](../work/birch-number-review.json)

The [Birch captures](../work/birch-numbers-static.html) and the [project decision](../PLAN.md) define the scope. Keep each numeral’s shape and use ten pixels between centers at 512-pixel width. Of 62 review entries, 42 are high-resolution cases outside business. **21 have a compact implementation, 20 need work or verification on Sycamore, and one is a fixture artifact.** The private trial below covers one of those 20. These are review rows, not a count of every number in the game.

## Coverage

| Review rows | Count | Sycamore evidence and remaining work |
| --- | ---: | --- |
| C01 | 1 | [Roster ages](digits-spruce.md) use the approved pitch. |
| C02–03 | 2 | [Star and weapon pages](creation-grove.md) retain the age spacing. See [Ellen’s 20](../work/sycamore/guard/camp/ellen/Luna/profile.png). These two pages are the next small shared case. |
| C04 | 10 | [Confirmation](../work/birch-numbers-static.html#C04) has separate portrait HP/LP and eight profile groups. [Translated headings](creation-stats.md) leave numeric placements unchanged. Treat these as open. |
| F01 | 3 | [Party HP and LP](ash.md) are compact on eligible rows. [Funds](../work/sycamore/guard/B/slots/menu.png) retain 16-pixel spacing on Sycamore. |
| F02 | 8 | The Equipment actor picker has [HP](digits-alder.md), [LP](digits-hazel.md), [WP](digits-rowan.md), [MP](digits-juniper.md), [attributes](yew-equipment.md), [both defenses and levels](yew-defense.md). See [combined checks](larch-menus.md). |
| F03 | 1 | [Events journal row numbers](../work/birch-numbers-static.html#F03) still need a multi-digit trace. |
| F05–06 | 2 | [Recognized skill costs](larch-costs.md) are compact. The [extra mark on injected skills](skill-linden.md) reproduces in Japanese. Exclude it from cost spacing. [Spell costs and selector](larch-levels.md) also have coverage. |
| S01–03 | 9 | [Save/Load](sycamore-saves.md) uses the [padded clock](laurel-clock.md) and compact HP/LP where space permits. [Wide legacy names](laurel-time.md) retain native point spacing. |
| E01–03 | 6 | The [equipped page](../work/sycamore/guard/forest/0/gear.png) still has widely spaced defense figures. Track totals, attack, candidate count, defenses and signed comparison/removal changes separately from F02. [Field counts](stack-digits.md) do not establish [armor comparison](../work/birch-numbers-static.html#E02) coverage. |
| B01–11, D01–04, F04 | 19 | These baseline screens are 256 pixels wide, including [Formation](../work/birch-numbers-static.html#F04). The 512-pixel policy does not apply. See also [victory payments](wallet-english.md). |
| T11 | 1 | Business remains deferred. |

The [shop](shop-digits.md), [field inventory](stack-digits.md) and [recipient](ash-digits.md) checks cover additional screens beyond those 62 recorded choices. This audit uses the linked controls and focused Sycamore captures. It does not repeat every earlier route.

## Funds trial

The [builder](../tools/sycamore_digits.py) accepts only Sycamore `5b5ee6d3…`. Its private test result is `7b656a93e23661a93a8aad69ef15d229e81b0f86aed45476f312e006ef980b77`. The right edge stays at x432, before the currency sign. The eight-column masks begin at x419 for units and step left by ten. This matches the shop. The space between the label and short amounts increases as a consequence of right alignment.

The first visit is ordinary Katarina play with 100 aurums. The [Mesen driver](../tests/mesen/sycamore_digits.lua) supplies only the wallet word at 7E:F31A before each later visit. The sequence includes the 10,000 carry limit, immediately followed by zero. Both captures use the same Select and B inputs.

* The original C5:DB79 conversion remains in place. Its packet is overwritten before the field commands arrive. At C5:3B22 the [helper](../asm/sycamore_digits.asm) loads the existing 44-cell atlas, calls C5:CBA8 again to obtain the native five places, and draws the shop masks into four formerly blank cells. The two omitted scanlines are blank in every digit. Code occupies 5C:1600–1ADA and graphics occupy 5C:2000–2AFF in the checked expansion mirror. No new graphics queue is required.
* D7:F510–F588 still has eleven records. Omitting five trailing blank map references and the blank before Funds allows the final line to include the existing colon and five amount positions. Unused references point to a blank tile or stay cleared. The 2,816-byte graphics packet and 209-byte layout packet retain their sizes.
* Across 15 paired openings, all 3,600 state samples, 90 party snapshots, 90 reconstructed full VRAM images and 6,268 brightness writes by frame, line and value agree. Only the expected glyph pixels change in the open menu. Eleven exit screenshots show a different torch pose. Each is byte-identical to a complete room screenshot in the Sycamore control. The checker requires both the exact torch bounds and that full-frame match.
* C5:3B64 finishes between 436 master clocks earlier and 250 later in the recorded cases, within one scanline. The trial is not cycle-identical. An early prototype shifted three later roaming outcomes. Trimming blank rows and balancing the reader restored identical [Snes9x forest records](../work/sycamore-digits/forest) across all eight item routes, including 104 screenshot comparisons, seven subsequent transitions and one route with no second transition in the recording. This checks the ordinary 100-aurum route. Other wallet amounts have Mesen menu checks only.
* The [Snes9x save](../work/sycamore-digits/saves/slots/menu.png) and [reload](../work/sycamore-digits/saves/load/load.png) follow the Sycamore B schedule. Both resulting SRAM files match their controls. The two main-menu views change only inside Funds. All slot and load pictures match.

## Recheck

Use `python3 -B -m unittest discover -s tests -p test_sycamore_digits.py` for [tests](../tests/test_sycamore_digits.py). With the Sycamore guard captures present, the following creates a fresh comparison without touching the original evidence.

```python
from tools import sycamore_digits as t
base = t.CART.read_bytes()
image = t.apply(base)
root = t.ROOT / "repeat"
t.replay(root, base, image)
print(t.verify(root, base, image))
t.gallery(root)
```
