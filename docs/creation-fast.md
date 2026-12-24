# Fast name deletion

[Every distinct name and preview](../work/creation-fast/verified/index.html) · [Empty field and return paths](creation-empty.md)

The 8 MiB Rowan Names test image `3aa994d5fd8a7b2f3dc3686868b5a045e8731671669ff95f8f0dc2c37a39f6d6` passed two cold boots in Mesen. The [controller driver](../tests/mesen/creation_fast.lua) chooses Julian and Katarina separately, moves from the heading to the A key and presses B nine times. The presses begin on frame 600, last two frames each and repeat every four frames. This includes extra deletes after reaching empty. The controller then presses A twice, also four frames apart.

The [checker](../tools/creation_fast.py) examined all 111 consecutive frames from 560 through 670 for each character. It compared all eight stored bytes, the length, the actor and each delete call. The first press changed the original four Japanese codes to **Julia** or **Katarin**. Every subsequent deletion retained the expected English prefix. Each extra press on empty left the stored bytes at `50`. The two inserts produced **A** and **AA**.

Every active tile and pixel matched. At frame 601 the stored name had changed while the map still showed the intact English name. Frame 602 switched to the edited tiles. The checker reads the two map rows at VRAM byte offsets `98CE` and `990E`, then checks both bitplanes of all eight visible 16-pixel cells against the Bold font. The intact map selects four English cells and four copies of a blank cell. Japanese source tiles remain in memory behind that map. No sampled frame selected them. After editing, the map selects the eight live cells, including the blue A immediately after each prefix.

Mesen screenshots showed each new mask one to three frames after the corresponding VRAM sample. The checker allows this lag while requiring every prefix in order, including the empty field with only the preview. All 222 screenshots passed. This covers frame-to-frame flicker for these inputs in Mesen. It cannot exclude a scanline-level artifact on hardware.

To repeat with a fresh directory, run the following from the repository root.

```python
from tools import creation_fast as fast
image = (fast.r.WORK/"rowan-hardware/RS3-Rowan-ExHiROM-Names.sfc").read_bytes()
root = fast.r.WORK/"creation-fast-repeat"
fast.replay(root, image)
fast.gallery(root, image)  # Runs verify before writing the HTML.
```
