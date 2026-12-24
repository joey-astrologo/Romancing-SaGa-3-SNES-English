# Yew inventory attributes

[Compare the Yew screenshots](../work/yew/digits/index.html) · [Spacing and implementation](ash-digits.md) · [Recording checks](../tests/test_yew_digits.py)

The two cartridges in this comparison include the same battle item and spell edits. Control `f92f093d` uses the original 16-pixel pitch for the seven attributes from Strength through Charm. Yew `f98767d2` uses 10 pixels. Reversing the nine attribute edits and recalculating the two header checksums reproduces the complete control. The trial also matches the cartridge at `work/yew/trial/test.sfc`.

The gallery opens with the same recipient on the same frame, enlarged. Julian's Strength is 20. His red Charm value is a single 6 with an empty tens column. The two pictures below it show the full menus, including Katarina's original 17 Strength. The Inventory recipient screen is the only layout covered by this comparison.

## Verified results

| Paired scenario | Attribute map changes | Recovery redraws | Latest return from screen blanking |
| --- | --- | ---: | --- |
| Skill Salts | 9095 | 16 | Line 258, clock 1076 |
| Twig of Life | 9095 | 16 | Line 258, clock 1076 |
| Switch to Julian | 9095, 9435 | 16 | Line 258, clock 1076 |
| Barrier Stone | 9491, 9589 | 32 | Line 258, clock 1082 |

Each row has the same map timing, recovery count and latest unblank on both images. The checks cover 10,564 matching state samples, 316 matching party and inventory snapshots, 36 visible screens, 298 graphics transfer samples and 192 consecutive group point maps. All 2,412 pairs of attribute maps have the predicted values and colors. The corresponding display blanking intervals all end within vertical blank.

Screenshots can differ in the animation phase of the portraits and moving point totals. The tests inspect the group recovery tiles and map in video memory directly. These recordings do not test physical hardware or any other menu.

## Recheck

The regression uses the [existing Inventory driver](../tests/mesen/ash_digits.lua). Each recorded run starts with a fresh boot and an assisted bag. The switch and group routes add a second party member and controlled point values. The game handles recovery, quantities, cancel and return to the field. No recovery value is supplied during the animation.

Run `python3 -B -m unittest tests.test_yew_digits tests.test_ash_digits` to recheck the local recordings and the earlier isolated prototype. For a new Mesen replay, give the script an unused output directory. It runs up to two workers. To recheck an existing recording, omit the replay and use the path containing `pairs`.

```python
from tools import ash_digits as digits, yew

base, image, _ = yew.images()
assert image == (yew.ROOT / "trial/test.sfc").read_bytes()
root = yew.ROOT / "digits/repeat"
hashes = dict(control=digits.r.sha(base), candidate=digits.r.sha(image))
digits.replay(root / "pairs", base, image, **hashes)
print(digits.verify(root / "pairs", image, **hashes))
print(digits.gallery(root, image, title="Yew", **hashes))
```
