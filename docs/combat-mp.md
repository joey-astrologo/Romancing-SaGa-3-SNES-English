# Battle spell points

[Compare JP with MP](../work/combat-art/mp/index.html) · [MP with the one-pixel speech gap](../work/combat-art/mp-tight/index.html) · [Squall trial](combat-art.md) · [Unrelated Skills cost investigation](skill-linden.md)

The four local Steam system strings that contain exactly JP in Japanese all say MP in English. The IDs are 382, 483, 523 and 553. This supplies a consistent translation for the SFC battle glyph. There is no evidence here assigning one specific Steam ID to this panel.

At 10444 and 10534 the game reads FE:F8C0–F8CF for WP. Thomas selects Squall and the same pair of read callbacks, FE:ABCF and FE:ABD6, identifies FE:F9C0–F9CF as the separate JP artwork at 10574. The adjacent LP mark, digits and slash have their own tiles. The art uses two 3 × 5 letters and shadows in one 8 × 8 tile. Changing the first letter requires five payload bytes. The reader, glyph pitch, panel width and game logic stay intact. The image also has two checksum fields.

The [observer](../tests/mesen/combat_mp.lua) reloads each cartridge's own checkpoint before Sarah's command, then uses ordinary controller input through Thomas's spell selection. The complete 128 KiB WRAM and 64 KiB VRAM snapshots at 10455 agree. At 10593 the only differences are seven bytes each inside the copies of the label tile at WRAM 8770 and VRAM 4570. The visual check requires the cost, slash and available points at the same pixel coordinates. Moving scenery under the translucent panel can vary in checkpoint screenshots. The full power-on screenshot at 10593 changes seven pixels at x184–185, y16–20. The P stays put. The entire speech frame at 11199 matches.

Both cartridges cast the spell. The command shows 1/6 and the battle record drops from six to five spell points. The long replay compares the complete event and label logs, 2,800 battle frames and the extended party trace through 15100. Coverage is specific to these samples on the private Inventory experiment. The shared tile would change any other panel that reads FE:F9C0. Those other contexts have yet to be traced.

Run the [focused tests](../tests/test_combat_mp.py) with `python3 -B -m unittest discover -s tests -p 'test_combat_mp.py'`. To reproduce locally in a fresh output directory, use the same prerequisites as the Squall trial.

```python
from tools import combat_mp as mp
image = mp.art.apply(mp.art.CART.read_bytes(), gap=3)
root = mp.ROOT.with_name("mp-repeat")
mp.replay(root, image)
print(mp.gallery(root, image))
```

The original comparison reused the matching Squall control. Recheck it with `mp.verify(mp.ROOT, image, control=mp.art.ROOT / "paired/trial")`. The one-pixel version also passed a separate cold boot, checkpoint and comparison, using `gap=1`, `mp.ROOT.with_name("mp-tight")` and `paired/tight`. Neither trial changes released builds.
