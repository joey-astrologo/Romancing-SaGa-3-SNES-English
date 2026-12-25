# Two more Kick titles in Khalid’s palace fight

[Side-by-side screenshots](../work/redwood/trial/kick-boss/index.html) · [Frame counts](../work/redwood/trial/kick-boss/results.json) · [Opening forest](hemlock-kick.md) · [Observer](../tools/redwood_boss.py) · [Tests](../tests/test_redwood_boss.py)

The Evil Ogre selects **Kick** twice on the normal Khalid route. The Kick overlay also covers this enemy because both fights put the attacker at 1597 with the same title origin 0105 and width 3. Both titles have 14 pixels of space on each side. The lower enemy name 悪鬼 stays Japanese. Steam identifies the enemy at FD:0B78 as Evil Ogre, record 31, and Kick at FD:35B2 as enemy skill 101.

| Selection | Title buffer differs | Visible in the game | Screenshot |
| ---: | --- | --- | ---: |
| 69,329 | 69,329–69,364 | 69,332–69,365 | 69,348 |
| 70,169 | 70,169–70,204 | 70,172–70,205 | 70,188 |

The controller replay starts from power-on without changing the party or forcing actions. Both sides use the Redwood trial, with Kick removed on the control. The new recorder wraps the existing throne route. The original and additional runs agree on each cartridge’s field and combat logs byte for byte. The verifier pins all four original log hashes.

## Picture and gameplay evidence

Of 6,684 video samples in the fight, exactly 68 differ. The additional 883 raw video buffers cover frames 69,328 through 70,210. The verifier checks each against the original per-frame digest and compares every changed pixel. Only the upper left title changes, within columns 32–69 and rows 7–20. Each of the two original panels and two English panels stays constant through all 34 visible frames. The result matches the same 127 white pixels and 125 outline pixels as in the forest.

All 24,851 field observations from 51,629 to 76,479 agree on the map, event, position, script, party, name and RNG. All 54 previously scheduled screenshots, initial approach, army trace, battle result and return path match. Bank 7F and the party agree at every sampled combat callback.

## Temporary differences

Timing inside the renderer does change. The first full-memory mismatch at 66,060 occurs during **Headbutt**, FD:360C, Steam enemy skill 110. The original game selects it at 66,058. That source takes the additional nonmatching comparison above 358A. The earlier forest routes did not exercise it. The patched routine sends it to the native renderer.

The video callback samples 74 different combat states. At the start of each Kick draw, one frame shows a partial Japanese glyph on the control and the empty checkerboard on the trial. The next 35 samples per use contain both complete English strips. Everything else in those samples matches. Two additional samples catch graphics writes one step earlier, at 67,468 in 9DA1 (0F to FF) and at 70,922 in 98B8–98B9 (1C55 to 0000). Both pairs agree immediately before and after those writes. Neither changes the displayed picture.

A second observer reads all 128 KiB after each emulated frame from 65,176 through 72,680. Each of the 7,505 captures is checked against its original field hash. Exactly 2,205 hashes differ, all within this interval. The verifier limits locations by category and pins the full ordered list of frame, address and byte pairs. The observations cover 236 addresses. The stack differs in 1,668 samples, temporary values at 09FA–09FC in 1,038, glyph scratch in nine, title cursor fields in two, title data in 72 and other graphics writes in three. Some samples count in multiple categories. The two observers take their samples at different points in a frame, so the individual in-progress writes can differ. All recorded full RAM hashes agree again from 71,148 through the end.

## Replay

The no-Kick control starts with `3d015c7e` and the candidate with `dfb1523e`. Both full cartridge hashes are checked. Use these local files to verify existing recordings or record the pair in a fresh directory.

```python
from tools import redwood_boss as b

root = b.ROOT
base = (root.parent / "no-kick.sfc").read_bytes()
image = (root.parent / "test.sfc").read_bytes()
if not root.exists():
    b.capture(root, base, image)
result = b.verify(root, base, image)
b.gallery(root, base, image)
```

Run `python3 -B -m unittest tests.test_redwood_boss tests.test_hemlock_kick` for the focused controls. No part of this observer changes the cartridge.
