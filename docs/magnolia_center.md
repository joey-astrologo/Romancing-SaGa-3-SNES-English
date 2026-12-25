# Battle announcements with a ten-pixel threshold

[Actual Mesen before and after](../work/magnolia_slots/center/index.html) · [Recorded checks](../work/magnolia_slots/center/results.json) · [Parent’s 116 spell pairs](magnolia_slots_matrix.md)

The trial moves the 14 spell names whose previous left and right margins differed by at least ten pixels. It counts the clear columns of paper between the lettering and the rounded edges. The final exclamation mark travels with the name, separated by three clear pixels. If an odd column remains, it stays on the right. Sunshine retains its 36/31 margins. The other 27 titles below the threshold also keep their existing placement.

| Announcement | Previous left / right | Centered left / right |
| --- | --- | --- |
| Star Fixer | 56 / 17 | 36 / 37 |
| Wall of Fire | 49 / 17 | 33 / 33 |
| Thunderclap | 46 / 17 | 31 / 32 |
| Stone Bullet | 45 / 17 | 31 / 31 |
| Shadow Servant | 40 / 17 | 28 / 29 |
| Water Column | 38 / 17 | 27 / 28 |
| Air Slash | 48 / 31 | 39 / 40 |
| Revive | 47 / 31 | 39 / 39 |
| Binding Thorns | 17 / 31 | 24 / 24 |
| Self-immolation | 30 / 17 | 23 / 24 |
| Stoneskin | 45 / 31 | 38 / 38 |
| Tremor | 30 / 17 | 23 / 24 |
| Wind Dart | 44 / 31 | 37 / 38 |
| Dancing Leaves | 28 / 17 | 22 / 23 |

## Evidence and limits

The 38 new pairs include 19 casts. They repeat Thomas’s battle checkpoint with temporary spell substitutions. Twelve spells have separate boosted, regular and zero-MP cases. Wind Dart and Air Slash use the longer action replay. Boosted cases grant MP and increase opposing HP. These are assisted examples. The comparison includes all 43,521 combat and random-cursor samples, command lettering and transfers, complete marked speech frames, and 1,278 video samples across the 36 list cases. The 28 unchanged names were measured in the earlier corpus. The centered trial reruns the affected cases only.

The announcement return at C2:CC37 runs 1,530 to 1,714 master clocks later on the same recorded frame. Both versions of Tremor start the mark on frame 11431 and finish on 11432, spanning vertical blank. The verifier checks its original upload on video sample 32, one later than the other list casts, counting from zero. The 396 brightness writes with measured clock differences move at most 24 master clocks within their original vertical blank scanlines. No observed command or action frame, MP charge, combat state or outcome changed.

## Implementation

The overlay rewrites only the selected existing 2bpp speech strips and their transfer exits. It guards the two nested return addresses before redirecting to a local copy of the mark call. Wind Dart and Air Slash share an exit and dispatch by the original source pointer. The final writes restore the nine affected rows of both tile columns, including letter strokes beneath the old punctuation for Binding Thorns. The verified mirror reservation covers 5B:F540–FFFF. The prior spell position logic and the protected 5B:DF98–DFDF area remain intact.

The Lua observer records both physical return addresses and the corresponding original probe stage. The control recaptures match the original spell recordings at the retained binary and trace probes. The overlay check compares all pixels in the unscaled announcement frames and every recorded byte of the surrounding transfer. It also checks all affected upload samples, including sprites and palettes, where video observations are available.

The private parent is `710a57c10bb033b7e8edb0f20dd2c6c8bf70ee1fb67afcba0e5c53b994fd3a51`. The resulting trial is `0536c02479e6b7963f48f6f4a0c1d969d21df6b23f41dea6d0c4c029d575db22`.

Run `python3 -B -m unittest tests.test_magnolia_center` with the private captures available. For a fresh local replay, use a new directory with `capture(folder, workers=3)` then `gallery(folder)`.

```python
from tools import magnolia_center as center

image = center.apply(center.CART.read_bytes())
evidence = center.verify()
summary = center.gallery()
```
