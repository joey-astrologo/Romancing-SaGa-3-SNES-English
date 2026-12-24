# Thirteen additional spell commands and announcements

[112 before and after screenshots](../work/larch-strips/pair/index.html) · [Timing and state checks](../work/larch-strips/pair/report.json) · [Earlier ten](larch-magic.md) · [Inventory](yew-spells.md)

The private candidate covers **34 of 42** spell names at Thomas’s first command position. These thirteen additions use Steam’s exact names, the existing Bold font, the native windows and three clear pixel columns before the game’s exclamation mark. Longer speech windows have more empty space on the left, particularly Sparkling Mist. They retain the same one-cell punctuation adjustment as the preceding ten.

| SFC | Steam skill | Name | Cells | MP | Opening stats after assisted selection |
| --- | ---: | --- | ---: | ---: | --- |
| AC | 173 | Dancing Leaves | 8 | 5 | Enemies defeated first |
| AE | 175 | Suction | 5 | 5 | Enemies defeated first |
| AF | 176 | Tornado | 5 | 8 | Disabled |
| B2 | 179 | Flashfire | 8 | 2 | Enemies defeated first |
| B3 | 180 | Self-immolation | 8 | 5 | 6 → 1 MP |
| B6 | 183 | Wall of Fire | 8 | 7 | Disabled |
| B8 | 185 | Stone Bullet | 8 | 1 | 6 → 5 MP |
| B9 | 186 | Berserk | 5 | 3 | 6 → 3 MP |
| C2 | 195 | Water Column | 8 | 6 | Enemies defeated first |
| C3 | 196 | Sparkling Mist | 10 | 2 | Enemies defeated first |
| C4 | 197 | Thunderclap | 8 | 7 | Disabled |
| C8 | 201 | Star Fixer | 8 | 5 | 6 → 1 MP |
| D3 | 212 | Shadow Servant | 9 | 10 | Disabled |

AB, B0, BE, CA, CB, CC, D1 and D2 still need other command paths or wider windows. These tests establish the first command position and formation only. Natural acquisition, other casters and later command rows remain unverified.

## What crossed a frame boundary

Five active five-cell cases finish C2:3817 at 10573 instead of 10572. Ten disabled eight-cell cases reach the intermediate C2:3813 at 10573 instead of 10574. A pair of end-frame screenshots can also sample different presentations of the scrolling window. The verifier therefore checks the data delivered to the video hardware.

* Both cartridges upload the command at 10578 for five cells, 10579 for eight and 10580 for nine or ten. The speech rows reach VRAM five frames after the staged text in all 17 casts.
* All 15 shifted cases received separate HDMA probes. All 154,120 writes to BG3 scroll registers 2111 and 2112 matched by frame, scanline, address and value. At line 33 the offset advances from 256 to 0 in 32-pixel steps. It reaches 0 at 10588 on the five-cell probes and 10589 on the eight-cell probes. The three formerly deferred labels therefore appear on the same schedule.
* Every one of the 61,020 INIDISP writes matched by frame, scanline, previous forced-blank state and new value. Horizontal positions within vertical blank varied by at most 46 master clocks. The 1,359 paired display samples cover BG3 configuration, VRAM 3000–7FFF, sprite RAM and palette. Only the expected staged rows changed. Sparkling Mist retains the native rail at x176, one tile earlier than the ten-cell estimate.
* The 39 pairs matched on 42,384 frames of actor data and random cursor, including cost, HP and MP trajectories. A, X, Y and the direct page matched except for the three saved interrupt address bytes at 09FA–09FC. The measurements pin the addresses and clock shifts.

Each cartridge has its own Thomas checkpoint at 10400. Every new case replaces only the temporary spell selection at 10516 in the opening-stat branch. The disabled branch sets current battle MP to zero. The display branch sets Thomas’s battle MP to 99/99 and both enemies’ battle HP to 999/999. Only the Mesen observer makes those adjustments.

## Timing correction and route checks

The first eight-cell transfer delayed the display and changed the random cursor at 10578. On Dancing Leaves the observed call moved 250 frames earlier. That candidate was discarded.

The retained eight-cell path checks the source bank and pointer, actor, formation, position and record class. It uses the earlier Hasten Time helper to skip one disposable single-byte Japanese glyph and restores the original draw state. A fixed loop balances this saving against the English transfers. The final command return falls 594–1,522 master clocks earlier within the same frame. The original seven-cell path stays intact. Shorter commands use a taken BCC in place of a redundant 16-bit mode instruction of equal duration.

The 21 prior spells contributed 36,006 matching samples, including ordinary Squall. Water of Life’s two speech probes took an extra 662 and 656 master clocks, with the same action frames, damage and state. The additional command PNG phase also appeared on the unchanged parent at 10597 in [a separate recording](../work/larch-strips/pair/water/1/c0/command.png). Snes9x matched all 18,347 army samples, 54,517 forest samples across eight item routes, and 104 forest screenshots.

## Rechecking

The private parent is `0c663c096b2da98e8e0605da9a790d4bbb915acbfc6cb82cf163408b6628218a`. The candidate is `11a6eee9b638c1f21480b58b127e23e78855b7b9e98e30581550d2b08cbe4e67`. Its edits occupy 5B:9E00–D37F after checking the expanded mirror through EFFF, two jump operands at 5B:7AA5 and 5B:7DB7, the branch displacement at EA:0EEA and six bytes of existing Cedar padding at EA:0F66–0F6B. Rollback reconstructs the parent exactly.

Run `python3 -B -m unittest tests.test_larch_strips tests.test_larch_magic tests.test_yew_magic tests.test_yew_spells tests.test_ash_actions` to check the recorded evidence.

```python
from tools import larch_strips as m

base = m.CART.read_bytes()
image = m.apply(base)
print(m.verify(m.PAIR, base, image)["frames"])
print(m.verify_follow(m.PAIR))
```

To capture fresh evidence in a new directory under `work/larch-strips`, use `m.replay(folder, base, image)`, `m.follow(folder, image)`, `m.verify_follow(folder)` and `m.gallery(folder, base, image)`. The preceding Larch recordings provide the checkpoint and earlier route controls.
