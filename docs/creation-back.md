# Returning from the name keyboard

[Compare both roster pages on Rowan and Juniper](../work/creation-back/index.html)

Pressing B on the heading above the letter grid returns to the selected roster. The original English patch showed Japanese cells in the heading and choice, and the first cell of Gender no longer joined its other two cells. Pressing B a second time went through the complete gender selection redraw and restored all labels.

The first roster visit uploads seven English cells. Returning from the keyboard took a second copy of the old native upload at `C5:87FE`, still using the same 448-byte transfer and the original Japanese graphics. The subsequent transfer replaces only the last ten cells of the 17-cell atlas. The [fix](../tools/creation_back.py) redirects just those five bytes to the same `FF:F380` code as the original English upload at `C5:8831`. There is no new storage. It leaves the input handler, actor and saved name untouched.

## Replay checks

The [Mesen replay](../tests/mesen/creation_back.lua) chooses each of the eight characters, presses B at frame 600 and presses B again at 750. At frame 611 it checks the same transfer destination and length on both cartridges. It saves the actual 448-byte source and captures 1,088 bytes of VRAM starting at byte offset `5A60` before entering the keyboard and after returning. The repaired pages must match the original English graphics in both planes. The checker independently compares all three labels against the Bold font. Player data, controller transitions and callback frames must match the control. Mesen’s walking sprites may differ in animation phase, so the pixel comparison excludes their columns.

Both the Rowan expanded parent `885321eb` and Juniper 4 MiB parent `f2c75669` passed all eight pairs. Applying this fix alone gave `4aa065b5` and `b4694276`. Separate Snes9x pairs for Julian and Sarah on both sizes matched every pixel outside the three labels, including the walking sprites. These comparisons exercise B on the keyboard heading. Removing the last letter from the grid follows a different path.

Run `python3 -B -m unittest tests.test_creation_back` for the local checks. With the project tools, Mesen and the Snes9x core available, the following Python generates both comparisons in a new work directory.

```python
from tools import creation_back as back, rowan_build, rowan_expansion
root = back.r.WORK / "creation-back-repeat"
parents = {
    "rowan8": rowan_expansion.relocate(rowan_build.build())[0],
    "juniper4": (back.r.WORK / "juniper1/test.sfc").read_bytes(),
}
for key, base in parents.items():
    image = back.apply(base)
    back.replay(root/key, base, image)
    back.snes(root/key, base, image)
    assert back.verify(root/key, base, image) == 8
    assert back.verify_snes(root/key, base, image) == 2
back.gallery(root)
```
