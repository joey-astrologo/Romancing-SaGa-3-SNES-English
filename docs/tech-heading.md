# Skills detail headings

[Ridge](preview-ridge.md) integrates the prototype originally tested on Summit. The detail view uses the existing English atlas at D7:F600 for Sword, Greatsword, Axe, Club, Shortsword, Spear, Bow, Martial and Ward. Forget remains a separate command. There are no edits to the atlas, learned skill data, command labels, descriptions or character records.

The selected screen reuses video memory. The first experiment referenced the category tiles directly and displayed stray pixels. The working approach copies the selected row from ROM to the menu's normal upload buffer. It pads shorter headings to four cells with blank tiles. The C5:4629 call site uses five bytes. EB:0700 holds the copy loop and EB:0750 holds nine offset and size pairs. The game still transfers 256 bytes to VRAM word address $39D0 and draws the original tile map.

## Verification

Run `python3 -B -m unittest discover -s tests -p test_tech_heading.py`. To compare cold boots on a new pair of ROMs, choose a new capture folder.

```python
from pathlib import Path
from tools import summit_build, tech_heading

base = summit_build.build()[1]
image = tech_heading.apply(base)
root = Path("work/heading-replay")
tech_heading.replay(root, base, image)
print(tech_heading.verify(root, base, image))
tech_heading.gallery(root, Path("work/tech-heading.html"))
```

The controller route uses Khalid's default Parry, Artful Slash and Sweep. It opens each category and returns to the list without seeding any skills. The verifier checks the draw addresses, transfer lengths, destination, untouched bytes after the upload, exact doubled Bold pixels, WP, all 128 bytes of Khalid's record and the entire return screen. Khalid can be one pose ahead on four screens. The only permitted animation frames are crops recorded on the unmodified control. This route covers empty learned lists. It does not prove every possible arrangement of learned techniques.
