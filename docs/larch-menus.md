# Larch menu verification

[Larch Mesen gallery](../work/larch-menus/index.html) · [Replays and checks](../tools/larch_menus.py) · [Regression tests](../tests/test_larch_menus.py)

The combined private cartridge `f35a2935` matched the [Yew Defense prototype](yew-defense.md) `8ff3c99d` on all seven routes. Rebuilding the full Larch image reproduced the test cartridge. The entire C5 bank and the expanded menu code and graphics in banks 5C–5F also match Yew Defense byte for byte.

## Seven paired routes

| Route | State samples | Complete VRAM snapshots |
| --- | ---: | ---: |
| Julian’s party, six switches and wraparound | 715 | 127 |
| Katarina, Silk Shirt removal and Skills entry | 1,621 | 66 |
| Equipment to Inventory and Skill Salts | 2,821 | 106 |
| Assisted attribute colors and width | 1,021 | 142 |
| Defense, weapon and magic level limits | 1,021 | 142 |
| Switch Inventory recipient | 2,641 | 3 |
| Barrier Stone group recovery | 2,641 | 3 |
| **Total** | **12,481** | **589** |

The verifier pins the Yew Defense recording files, then compares Larch traces, screen blanking records, sampled video memory, party records, bag data and transfer buffers with them. All matched. This includes the complete Julian opening trace. Julian’s party and Katarina’s equipment change use ordinary controller input. The other routes use prepared bags, party records or display values. The bounds fixture includes 100 and 255 to verify the old handling of out-of-range saved levels.

The original [defense checks](yew-defense.md) also run on Larch screenshots against the earlier selector with native spacing. They inspect 33 panels and 1,206 consecutive Inventory map samples. Sprite animation may be on a different tick in the screenshots. The tests compare the actual game data and the numeral masks independently.

## Additional number checks

The four earlier [Inventory recipient scenarios](yew-digits.md) use Skill Salts, a Twig of Life, a changed recipient and a Barrier Stone. The last two share recordings with the seven routes above. The seven primary attributes match Yew's compact map across all 2,412 sampled frames. The checks also cover 36 visible panels and 18 party rows with their warning colors. The earlier Yew reference has the original defense and level numbers, so the verifier permits precisely the reviewed tile substitutions in those fields.

A separate bag replay supplies eight slots on each of 13 visits. All 104 quantities, including every value from 1 to 99, have the expected ten-pixel pitch and numeral shapes. Item names and quantities match the earlier stack trial. All 3,811 sampled states agree with that trial. Both Yew Defense and Larch also agree on every transfer timestamp. All 3,799 sampled map uploads finish in vertical blank. The 13 bag openings finish on line 252 on both images. The earlier isolated stack trial had finished on line 0. These results cover the recorded emulator inputs and fixtures.

## Reproduce

Run `python3 -B -m unittest tests.test_larch_menus tests.test_yew_defense tests.test_yew_equipment tests.test_yew_digits tests.test_ash_digits` to check local evidence. The recordings use the private Yew and Yew Defense controls. To re-record the Larch side and both quantity runs, choose a new directory. The driver runs up to two Mesen workers.

```python
from tools import larch_menus as menus

image = menus.CART.read_bytes()
root = menus.ROOT / "repeat"
menus.capture(root, image)
print(menus.verify(root, image))
print(menus.gallery(root))
```
