# Empty player names

[Julian and Katarina screenshots](../work/creation-empty/verified/index.html)

The [Mesen recording](../tests/mesen/creation_empty.lua) enters the name keyboard from each of the eight characters and presses B eight times in the letter grid. At frame 840, Start with the field empty visits the original rejection at `C5:9011`. Moving to OK and pressing A at frame 930 reaches the same rejection. The blue letter over the empty field is a preview. The eight stored bytes are all `50`.

Pressing B on the heading returns to the roster. Selecting the same hero again restores the original Japanese name bytes and the English display. The recording accepts the intact name, returns from the star screen, removes one letter, accepts, backs out and selects the same hero a third time. It clears the name again, chooses the lowercase page, enters two a’s and confirms with OK. The existing keyboard capitalizes the first letter even when the preview is lowercase. The accepted name is **Aa**. Returning from the star screen preserves those bytes and their displayed letters.

The [checker](../tools/creation_empty.py) passed all 440 sampled frames on Juniper 4 MiB `3614487c`. It compares the stored name, player name length, visible field including the blue preview, both roster returns and the acceptance and rejection paths. It does not alter the cartridge.

```python
from tools import creation_empty as e
image = (e.r.WORK/"juniper2/test.sfc").read_bytes()
root = e.r.WORK/"creation-empty-repeat"
e.replay(root, image)
assert e.verify(root, image) == 440
e.gallery(root)
```
