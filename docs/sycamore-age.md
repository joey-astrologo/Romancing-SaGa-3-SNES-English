# C02 and C03 · Setup ages

[Compare the Mesen captures](../work/sycamore-age/index.html) · [C01 reference](digits-spruce.md) · [Builder and verifier](../tools/sycamore_age.py) · [Assembly](../asm/sycamore_age.asm) · [Driver](../tests/mesen/sycamore_age.lua) · [Tests](../tests/test_sycamore_age.py)

This private layer follows the [Funds trial](sycamore-digits.md). Its SHA-256 is `614daa58fa357199f46f410b956907218537289bd18a376903c6f84773c132f7`. All eight characters now use the same compact age figures in selection, star choice and weapon choice. The ages remain the original Japanese game’s values. The centers are ten pixels apart, using the same inset of ten within the original 32-pixel space as C01. The title and **yr** stay where they were.

## Layout

At E6:E1B6 the setup reader stops padding the title after the first word of cell seven. All eight titles fit in six cells. E6:E1BD now fills the last two cells at VRAM byte addresses 7C60–7CDF with the actor’s age. The helper skips empty margins in the transfer and explicitly clears them. C5:90CC and C5:9190 keep the original eight-cell title packets but replace their last two graphics references with blanks. The original decimal call at C5:9095 still runs. The left title helper points its pending two-place age at the compact graphics. The keyboard and confirmation use their original title and name placements.

The expansion mirror check covers 5C:2B00–30FF. Code ends at 5C:2C40. Eight pairs of cells occupy 5C:2D00–30FF, indexed by actor rather than roster order.

## Evidence

* Eleven paired Mesen routes cover all protagonists, declining Katarina’s confirmation, wrapping both lists and returning to stars, and entering eight W characters for Sarah. The latter uses the current deletion behavior to remove all five default letters. Across 63 screenshot pairs, the verifier checks the original and compact numeral masks and rejects changes outside the age except for independently recorded walking poses. It also reconstructs all 45 paired VRAM snapshots and compares party bytes.
* The initial graphics reader finishes between 14 master clocks early and 12 late. The eight default runs reach both map readers and the subsequent confirmation and opening events at the same clocks. On the eight-W path the right packet finishes six clocks early and the next prompt call is 74 clocks late, on the same frame. The following weapon prompt call matches. No button timing changed.
* Snes9x samples the eight opening seeds at frame 850. The seeds remain B0, B6, B3, B5, B0, B8, B1 and B2 in roster order. The [first draft](../work/sycamore-age/first/Julian/snes9x.json) differed despite matching Mesen seeds. Accounting for the blank margins and balancing the map loops restored the [control](../work/sycamore-age/control/Julian/snes9x.json) and [trial](../work/sycamore-age/trial/Julian/snes9x.json) result. A separate controller-only [ABC run](../work/sycamore-age/trial/abc/core.json) matches the field and battle state through frame 10,460. Its only changed screenshot shows the age.

The separate [C04 portrait trial](sycamore-portrait.md) builds on this version. Neither changes the public build.

## Recheck

Run `python3 -B -m unittest discover -s tests -p test_sycamore_age.py`. A fresh recording uses a new directory.

```python
from tools import sycamore_age as t
base = t.cart()
image = t.apply(base)
root = t.ROOT / "repeat"
t.replay(root, base, image)
print(t.verify(root, base, image))
t.gallery(root)
```
