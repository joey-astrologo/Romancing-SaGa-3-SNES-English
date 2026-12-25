# C04 · Confirmation portrait HP and LP

[Before and after](../work/sycamore-portrait/index.html) · [Party reference](../work/pine-party/roster/party/index.html) · [Builder](../tools/sycamore_portrait.py) · [Assembly](../asm/sycamore_portrait.asm) · [Driver](../tests/mesen/sycamore_portrait.lua) · [Tests](../tests/test_sycamore_portrait.py)

The parent is the [setup age trial](sycamore-age.md). This separate 8 MiB test has SHA-256 `8409b957033b5966bf3060596891372cd81014f731df4c5047b584e2d33c67c0`.

The left portrait uses the Party menu’s existing small figures at ten-pixel intervals. HP starts in the first slot beside its label. LP shifts one 16-pixel cell to the left, matching Party. The right-hand defenses, HP, LP, Tech, Spell, attributes and levels keep their current spacing. Those eight review rows remain open.

## How it works

The character’s starting HP and LP are still zero when the name graphics are prepared. By C5:9711 the game has calculated both. The local wrapper at C5:96FB prepares the unchanged name packet, calls the native points writer at C5:D07A and redirects the portrait row to compact numbers. The LP label and digits use the palette from that writer.

The old 17-cell question and response packet contains blank space after **Are you sure?**. At C5:2A12 the new reader copies the pre-expanded packet and fills two empty cells at VRAM 27C0–283F with the current point values. It reuses the party tables at 5F:0000 and 5E:8000. C5:9754 keeps the same twelve-cell question row and redirects its three trailing references to blank tiles. The prompt, answers, name field and stat calculations are unchanged. The new 5C:3100–383F allocation is checked against the expansion mirror.

The old C5:F96C call for that single prompt is gone. A trace that counts entries there will see one fewer. The verifier checks the complete resulting graphics and tile maps, including the unchanged question, choices and player name. Other uses of C5:F96C keep their current behavior.

## Evidence

* The same eleven paired Mesen routes as C02–03 cover the eight ordinary defaults, an eight-W name, declining after selecting No, and a changed star and weapon. All 45 full VRAM reconstructions and paired party snapshots match. The 63 screenshot checks include HP from 50 to 175. Changing Julian’s selections changes HP from 75 to 90. LP is 10 on every observed route, so alternate LP colors are outside this evidence.
* The [26 consecutive frames](../work/sycamore-portrait/trial/Julian/step720.png) around Julian’s confirmation first show the changed digits at [731](../work/sycamore-portrait/trial/Julian/step731.png). The settled view at [745](../work/sycamore-portrait/trial/Julian/step745.png) has the same placement. There is no intervening old number or transient graphics in these captures.
* All six watched calls preserve their frame, operands and buffer sizes. The prompt reader finishes 18–30 master clocks earlier. The subsequent call lands either 20 clocks earlier or 26 later. The eight Mesen and Snes9x opening seed checks match. The [ABC recording](../work/sycamore-portrait/trial/abc/core.json) also matches every state and screenshot through the forest battle at frame 10,460.

Run `python3 -B -m unittest discover -s tests -p test_sycamore_portrait.py` or repeat the measurements in a new directory.

```python
from tools import sycamore_portrait as t
base = t.cart()
image = t.apply(base)
root = t.ROOT / "repeat"
t.replay(root, base, image)
print(t.verify(root, base, image))
t.gallery(root)
```
