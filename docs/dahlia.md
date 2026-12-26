# Dahlia · Evil Ogre

The selected B uses the exact Steam enemy name **Evil Ogre**, verified against Japanese 悪鬼 at FD:0B78 and the paired remaster archive, enemy slot 31. The red target and blue attacker panels both have 60 pixels inside the frame. The 47-pixel Bold ink leaves six pixels on the left and seven on the right. The extra pixel stays on the right. The original enemy records are untouched.

[Selected B on two routes and three alternate inputs](../work/dahlia-fix/narrow/index.html) · [Original A/B comparison](../work/dahlia/widths.html) · [Measurements](../work/dahlia-fix/narrow/results.json)

## Build and replay

Use the existing local Azalea cartridge, Steam database and source ROM. Work stays private. No staged cartridge changes are required.

```python
from tools import dahlia_fix as f, dahlia_check as c

parent = f.d.parent()
trial = f.apply(parent)
assert f.d.r.sha(trial) == f.SHA
data = c.verify()
```

For another clean replay, supply an unused folder to `c.record(folder, trial)`, then call `c.gallery(folder)` to export the preview PNGs, measurements and HTML. The controls remain the recordings under `work/dahlia/paired/control` and `work/azalea/paired/khalid`. Only the original paired digests qualify for this check. Run `PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_dahlia.py'` for the focused tests.

| Image | SHA-256 |
| --- | --- |
| Azalea | `41f0348c7daaf9ccb965db286b0f543cc15425ac01693bf972087b796b1ea197` |
| Earlier roomy trial, rejected | `304cf5242848a0f9a6e6de663c6165e03dea9bc26c5c18db7237dbf0c00103b5` |
| Corrected B | `5e0899fb47bfe3d1df025c3a35eabc4c155d65006889d42ccabe45aa1665f7d7` |

The changed hooks are C2:44D6–44D7, ED:6074–6078, 5E:CB04 and 61:82CF–82D0. The guarded expanded mirrors are 5E:CB70–CB7F, 5E:B030–B27F and 61:8D50–905F. Checks compare all three to stock and search direct long references and event extents. The lower branch checks FD:0B78, grid 1307, width 3 and actor 1597. The upper requires the regular grid, origin 0105, FD:0B78 and width 2. Both use the original second glyph to finish the draw and replace the picture before display.

## Why Khalid failed

The first B admitted extra target pages, including Faye at FD:1200, and its Lobo fallback at FD:0B80 ran six master clocks long. A fresh cold run preserved the rejected capture in `work/dahlia-fix/failed/second`. Snes9x reported the expected 8 KiB SRAM at boot. Six groups of screenshots were repeated, including the Katarina and Mikhail frames. The first changed WRAM digest was 52,779, after Lobo. Stack sampling diverged at 52,837 and the field trace outside that digest changed at 60,259. The original boot guard remains enabled.

The correction seeds carry with a same-length compare at C2:44D6. PLX restores N and Z, and the intervening STX and long calls preserve carry until ED:6074. Subtracting 0B and comparing with 07 selects pages 0B through 11. Page 12 now keeps its earlier fast path. A sweep from the recorded Khalid checkpoint restored the Lobo CPU phase with 168 clocks in the low delay. The previous 174-clock path reproduced the drift. The original selector and trial are still reproducible through `tools.dahlia.build(parent, True)`.

## What was measured

| Snes9x sequence | Paired frames | Upper frames | Lower frames |
| --- | ---: | ---: | ---: |
| Katarina victory | 8,449 | 646 | 224 |
| Khalid palace | 11,137 | 501 | 160 |
| Alternate target, back and cancel | 2,538 | 420 | 0 |
| Total | 22,124 | 1,567 | 384 |

The checker matches all 235 ink and 234 outline pixels, both inner edges and all pixels outside the panels on every changed frame. Katarina and Khalid reach B59 and B69 with the same party, cursor, controller, field and battle outcomes. Thomas has 129,416 matching turn samples and identical captured video, RAM and CPU files through 137,415.

Internal snapshots are not identical. During a draw the name pointer can advance by two bytes, and the lower grid can move from 1307 to 1309. At 24,775, 25,815 and 27,051 three native FE draw pointers were four bytes ahead with matching screen, combat digest and actor. Work RAM also differs transiently during the clears beginning at 30,202 and 71,821. The final samples differ only in dormant stack bytes and, for Khalid, 09FA. The full artifacts are pinned alongside the explicit gameplay checks.

Mesen covers 26 assisted upper cases and three lower cases. For the matched name the upper return moves six master clocks on the same scanline and the lower return is exact. The forced wrong-width and wrong-bank upper cases change by +42 and −146 clocks respectively. The wrong lower actor changes by +306. The rejected probes retain their prior pictures and return registers. The 2,800-frame lower battle state matches in each pair. Hardware verification remains open.
