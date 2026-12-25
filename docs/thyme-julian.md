# Julian’s field redraw after the forest

[Four paired frames](../work/thyme/trial/combat/julian/full/index.html) · [Measurements](../work/thyme/trial/combat/julian/full/results.json) · [Cold replay and verifier](../tools/thyme_julian.py)

The Julian controller route reached camp with the same timing, party, inventory, input schedule, RNG and dialogue. Two display effects require care when interpreting the evidence.

- At frame 23,855 the forest lighting differs at 21 pixels on row 5. The next frame agrees. None of the text changes. The comparison checks all 25,301 Snes9x video callbacks from frame 3,300 through 28,600, the full frame hashes, the exact differing pixel positions and the sole WRAM difference at that frame, rendering scratch 09FA.
- At 25,364 the game is clearing work RAM to FF between the forest and the field. The routine at FF:104F seeds 2400 with FFFF and executes MVN at FF:105C. This copies the fill forward using DB 7E and the two-byte separation between X and Y. The combined trial has progressed four bytes farther at the sample. All 28 recorded screens around this clear are black.

| Frame | Control Y | Trial Y | Difference in full WRAM |
| --- | --- | --- | --- |
| 25,363 | Before fill | Before fill | None |
| 25,364 | 2496 | 249A | 2496–2499 from 45 4A 04 55 to FF FF FF FF |
| 25,365 | 420B | 420F | 420B–420E from 22 2D 45 24 to FF FF FF FF |
| 25,366 | 5F80 | 5F84 | None |

The original sampling format stores 2,710 bytes per frame. Its last slice spans 2000–257F, so only the first of these two groups appears in the compressed Julian record. The check requires exactly those four bytes at decompressed offset 59,795,916 with the original and replacement values. It also pins the full CPU observations and checks the program counter, remaining byte count, X and Y during the fill. The routine itself is unchanged.

## Why the phase differs

The additional title dispatch first changes the return stack on frame 21,084 after Brusque Slice at position 153D. The next title entering this dispatch is Headsplitter at position 155B on 23,165. Both fall back to Japanese on this route. The added checks affect the cycle at which the emulator samples the renderer. A later intermediate graphics pointer reads FE:9D8E versus FE:9D8A on frame 23,743. The recorded actors, positions, widths, battle status and RNG remain equal. These are two remaining untranslated title positions.

From reset, the Thyme control without the [five action edits](thyme-actions.md) reproduces the complete Basil state stream. The full cartridge reproduces the integrated Thyme stream. Both use the original Julian controller driver. The verifier requires both exact cold streams, the same event and party record on every frame, and the matching source cartridges. The ordinary keyboard comparison remains strict for all other routes.

```python
from tools import thyme_julian as j
before = j.t.b.FINAL / "routes/julian"
after = j.t.FINAL / "routes/julian"
print(j.compare(before, after, "states.z"))
```

For a new directory, use `j.replay(root)` followed by `j.gallery(root)`. Run `python3 -B -m unittest discover -s tests -p test_thyme_julian.py` to exercise the cold comparisons and rejected differences. No cartridge bytes are changed by this investigation.
