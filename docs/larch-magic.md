# Larch battle spells

[Paired Mesen screenshots](../work/larch-magic/index.html) · [Measurements](../work/larch-magic/report.json) · [Previous six](yew-magic.md) · [Full inventory](yew-spells.md)

The private Larch cartridge adds ten Steam names to Thomas’s first battle command and announcement. This brings measured coverage of that position to 21 of 42 spells. Each command keeps the original window and cost, including the gray disabled style. Each announcement keeps the game’s own exclamation mark and three clear columns after the last letter. No new abbreviations or font choices were needed.

| SFC slot | Steam skill | Name | Cells | Cost | Opening stats with assisted selection |
| --- | ---: | --- | ---: | ---: | --- |
| AD | 174 | Binding Thorns | 7 | 4 | 6 → 2 MP |
| BD | 190 | Gilded Touch | 7 | 6 | 6 → 0 MP |
| C7 | 200 | Heat Wave | 7 | 4 | 6 → 2 MP |
| CF | 208 | Soul Freeze | 7 | 6 | 6 → 0 MP |
| B5 | 182 | Birdsong | 6 | 3 | 6 → 3 MP |
| B7 | 184 | Revive | 6 | 16 | Disabled |
| BC | 189 | Earth Heal | 6 | 4 | Enemies defeated first |
| C6 | 199 | Sunshine | 6 | 1 | 6 → 5 MP |
| C9 | 202 | Daybreak | 6 | 7 | Disabled |
| CE | 207 | Moonglow | 6 | 2 | Enemies defeated first |

## Measurements

Both sides use their own Thomas checkpoint at 10400. Every new spell uses an assisted substitution at 10516 of the temporary entry at 7E:14E2. The six-MP case keeps ordinary battle stats. A second fixture sets current MP to zero. A third sets Thomas’s battle MP to 99/99 and both enemies’ battle HP to 999/999 to let every spell reach its announcement. These changes exist only in the observer. The trial does not demonstrate natural acquisition, other casters, subsequent rows or every party configuration.

The 30 pairs matched on 28,944 samples of 7E:2000–24FF and 7E:0914–0915, including MP, HP and random cursor. A, X, Y, direct page and all command draw frames matched. The extra transfers cost 25,458–25,766 master clocks for six cells and 29,502–29,664 for seven. The tests also verify the exact command strips inside the 12 KiB staging buffer, the visible lettering and outline, adjacent cost and frame, all 16 announcements, punctuation and MP trajectories. Disabled Revive and Daybreak remain unavailable at six MP. The separate 99 MP runs spend 16 and 7 respectively.

All 11 earlier spells were replayed, including ordinary Squall from power-on, with 31,715 matching samples. The ten extra speech comparisons add 484 master clocks by the Water of Life return at C2:CC1E and 496 by C2:CC37. Those are the only two changed clock probes on that route. The next damage draw at 11890, the action frames and the complete sampled battle state match. Prior command checks compare the actual staging bytes and lettering because scenery under the translucent menu can vary. The Snes9x checks matched all 18,347 army samples, all eight forest item routes including later roaming, 54,517 forest samples and 104 forest screenshots.

## Where coverage stops

A trial also translated Suction, Tornado and Berserk. The extra five-cell transfers pushed active C2:3817 from 10572 to 10573 despite all sampled actor data matching. An experimental early gate in Cedar’s command path affected the army replay from 23003. A second version moved the disabled draw back a frame. All three five-cell commands and the early gate are excluded from this candidate. The remaining rows comprise 13 that require other strips or timing work, two shorter commands and six that need more room.

## Storage and checks

The required six-spell parent is `78da67eef17212e10b972215e64000c77c85b7b625da02ec5ea6cb50df44aed7`. The final isolated image is `0c663c096b2da98e8e0605da9a790d4bbb915acbfc6cb82cf163408b6628218a`. The builder reconstructs its parent, checks the Steam and original ten-byte source records, then verifies the unused expanded mirror against 1B:7900–9FFF. Only the two previous fallback jump operands at 5B:63FD and 5B:6577 change outside 5B:7900–9DBF and checksum fields. The base game’s original tiles and Cedar hooks stay untouched. The seven-cell speech copy includes the extra tile at x224. The six-cell copy starts at x128 and ends at x215. Both move the native mark left by one 14-pixel step.

Run `python3 -B -m unittest tests.test_larch_magic tests.test_yew_magic tests.test_yew_spells tests.test_ash_actions`. Recheck the private captures with the following calls.

```python
from tools import larch_magic as m

base = m.CART.read_bytes()
image = m.apply(base)
print(m.verify(m.ROOT, base, image)["frames"])
print(m.verify_follow(m.ROOT))
```

For new recordings choose a fresh directory beneath `work/larch-magic` and run `m.replay(folder, base, image)`, `m.gallery(folder, base, image)`, `m.follow(folder, image)` and `m.verify_follow(folder)`. The existing six-spell images and control captures are required for comparison.
