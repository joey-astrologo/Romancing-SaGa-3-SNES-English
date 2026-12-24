# Holly spell commands and centered speech

[Actual Mesen comparisons](../work/holly-short/index.html) · [Approved mockup](../work/holly-short/spacing.html) · [Measurements](../work/holly-short/report.json) · [Earlier coverage](larch-strips.md)

Sparkling Mist and Flashfire now match option B pixel for pixel. The name and mark move 23 pixels left together, from 63 and 17 pixels of clear space to **40 on each side**. There are exactly three blank columns before the exclamation mark. The other announcements keep their existing placements.

Snooze and Corona bring coverage to **36 of 42** Steam spell names at Thomas’s first command position. Both have three-cell command windows and 36 pixels of English ink. Both fit the existing window with a 17-pixel gap on each side of the announcement and a three-pixel gap before the native mark. The six names still requiring wider layouts are Dragon's Descent, Hypergravity, Ray of Hope, Parhelion, Lunar Mirror and Glamor Glow.

| SFC | Steam skill | Name | Six MP, assisted selection | Display fixture | Speech screenshot |
| --- | ---: | --- | --- | --- | ---: |
| AB | 172 | Snooze | 6 → 3 MP | 99 → 96 MP | 11199 |
| CA | 203 | Corona | Disabled | 99 → 90 MP | 11199 |
| C3 | 196 | Sparkling Mist | Enemies defeated first | 99 → 97 MP | 11666 |
| B2 | 179 | Flashfire | Enemies defeated first | 99 → 97 MP | 11645 |

Each cartridge boots through ordinary Squall to obtain its own Thomas checkpoint. The observer substitutes the temporary spell list at 10516. Additional fixtures provide zero MP for disabled commands and 99 MP with 999 HP per enemy to observe each cast. The original battle and actor records on disk are unchanged. This tests the recorded formation and command position. It does not establish natural spell acquisition or later party slots.

## Timing and placement

The two short commands take the existing under-four branch at FF:E61D. A four-byte trampoline at FF:E5FC uses the end of a verified sixteen-byte FF gap. The preceding Mirage Blade transfer ends at FF:E5EF. The new command routine checks source, position, width, formation and actor, then restores A, X and the existing return path. The English panel loads into BG3 at 10578. Both native speech windows place punctuation at x204.

For Sparkling Mist and Flashfire, the two named speech exits check both complete stacked return addresses before selecting a local copy of the native mark handler. An early experiment assumed a single return and failed before the mark. That version was discarded. The retained routine preserves the inner return to D9:E580 and routes the outer one to 5B:D980, where a guarded copy of the stock code draws punctuation. Nine pixels are moved to the approved position before the original code resumes at C2:CC37. The observer records both returns, verifies the restored stack pointer, actor state, native mark and exact staged tiles, and compares every screen pixel to the approved shift.

The twelve comparisons match across 12,692 actor and random cursor samples. The 18,151 brightness writes agree by value, frame, scanline and previous blank state. Command frames, meter deductions, palette, sprite data, display layers and VRAM update times agree. Four other short spells retain their existing rendering on 5,166 additional frames. Water of Life’s speech checks cost 110 and 104 additional master clocks respectively. Its frame, damage and state checks match. Independent Snes9x checks matched 18,347 army samples, 54,517 forest samples and 104 forest screenshots.

## Private reproduction

The parent is Larch Strips `11a6eee9b638c1f21480b58b127e23e78855b7b9e98e30581550d2b08cbe4e67`. The intermediate short-spell cartridge is `eab6bf7324e27dd59e6f947537ae4653d2710919fb6a78d1129c11c882520135`. The final private cartridge is `ce0c84a72a46709158264b6b5d53c98016c0838787e285737eb523ff37b69b3a`. The two changes use 5B:D400–DA63 in previously unmodified mirror space. They also update the short branch displacement, the four-byte trampoline, a prior speech jump, two named exit operands and the two existing speech strips. The tests reverse both layers byte for byte.

Run `python3 -B -m unittest tests.test_holly_short tests.test_larch_strips tests.test_larch_magic tests.test_yew_magic tests.test_yew_spells tests.test_ash_actions`.

```python
from tools import holly_center as m

base = m.CART.read_bytes()
image = m.build(base)
print(m.verify(m.ROOT, base, image)["frames"])
print(m.verify_follow(m.ROOT))
```

For fresh recordings under a new private folder use `m.replay(folder, base, image)`, `m.follow(folder, image)`, `m.verify_follow(folder)`, then `m.gallery(folder, base, image)`. Earlier Larch Strips captures supply the prior speech controls. No shared cartridge or release was changed.
