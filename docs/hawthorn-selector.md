# Hawthorn selector timing

[Correction](../tools/hawthorn_selector.py) · [Tests](../tests/test_hawthorn_selector.py) · [Snes9x recordings](../work/hawthorn-selector/timed/forest) · [Menu recordings](../work/hawthorn-selector/timed)

This private trial applies only to Hawthorn `4a032320cf440bfb4d5dc188ae6453dd23a159f7ebefc5bd3da99b92d8faffab`. Its SHA-256 is `2a7c482f27e8bfaa3a43d85e9d3aa6b69454c8ae2712525cd039f60f1df9b563`.

## What changed

The [eight forest item routes](../tools/item_forest.py) open Equipment before Inventory. Changing only the fallback for other menu commands left item 1's next encounter 94 frames late. Restoring the Equipment dispatch time restored the original result. The earlier menu code added a subroutine at `5D:FF00` to accept Skills and Spells. It ran on every entry and actor switch, including Equipment.

Both hooks enter with an eight-bit accumulator and sixteen-bit index registers. At `5D:FB42` the trial tests the menu byte directly, avoiding the adjacent actor byte. It compares with 3, uses immediate `BIT #0` to balance two bus reads while preserving carry, then widens the accumulator with `REP #$20`. The carry branch rejects commands 03–FF. The caller restores the original processor status. The accepted branch immediately loads a new 16-bit party count. The fallback handlers also load fresh values before using the full accumulator.

The party guard moves forward one byte, through `5D:FB7A`, without changing its bytes or relative branch distances. Commands 00, 01 and 02 still require one to six party members and every title below 28. The original subroutine stays in place without a caller. No changes touch the C5 wrappers, equipment calculations, controller logic or randomization.

| Selector prefix | Slow bus transfers | Internal clocks | Master clocks before branch |
| --- | ---: | ---: | ---: |
| Laurel, REP then 16-bit LDA and AND | 9 | 6 | 78 |
| Trial, 8-bit LDA, CMP, BIT then REP | 9 | 6 | 78 |

Both conditional branches cost 16 further master clocks plus 6 when taken. The intended Skills and Spells routes still enter the new panel. The comparison applies to identical paths on Equipment and on other commands that fall back.

## Evidence

All 54,517 Snes9x frame records match the corresponding [Laurel controls](../work/laurel/clean/forest) exactly. The 104 screenshots also match, including Equipment, Inventory, field return, roaming and the end of each replay. Seven routes enter a second fight at the same time and with the same observed HP values. On item 3 neither version reaches another fight by the end of the observation window. These checks use one absolute button schedule per item.

Three Mesen runs exercise Skills, Spells and assisted limits against the previous Hawthorn recordings. They compare the complete controller and draw traces, 7,623 state samples and 1,012 VRAM, sprite and party snapshots. The pixel tests use the earlier control for 42 settled panels and 22 list views. Brightness writes remain on the same frame and scanline. Some horizontal timings differ within a scanline. A separate test covers every possible two-byte command and actor pair. The replay coverage does not establish results for arbitrary future inputs or hardware.

## Recheck

Use a fresh directory and call `s.replay(root,image)` before verification for a new capture. These checks use the existing controls under `work/hawthorn/actor/levels` and `work/laurel/clean/forest`.

```sh
python3 -B - <<'PY'
from tools import hawthorn_selector as s
image=s.apply(s.CART.read_bytes())
root=s.ROOT/'timed'
print(s.verify(root,image))
PY
python3 -B -m unittest tests.test_hawthorn_selector
```
