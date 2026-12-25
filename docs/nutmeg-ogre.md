# Evil Ogre in the palace battle

[Compare both widths](../work/nutmeg-ogre/index.html) · [Results](../work/nutmeg-ogre/results.json) · [Builder](../tools/nutmeg_ogre.py) · [Tests](../tests/test_nutmeg_ogre.py)

This private experiment adds **Evil Ogre** to the lower enemy name panel in Khalid’s palace fight. The builder checks the eight bytes at FD:0B78 against enemy slot 31 and requires 悪鬼 in both Japanese sources and Evil Ogre in the local Steam archive.

The original 44-pixel interior cannot hold the full Bold name. The white letters span 47 pixels and the outline adds one pixel at each end. Both candidates keep the original word space and left border. A and B use the same 235 white pixels and 234 outline pixels. The extra pixel of horizontal space goes on the right.

| Cartridge | Interior | Left and right gaps to white ink | Rightmost column | SHA-256 prefix |
| --- | ---: | ---: | ---: | --- |
| Nutmeg | 44 px | Japanese control | 85 | `29177d3b` |
| A | 52 px | 2 / 3 px | 93 | `9b139f37` |
| B | 60 px | 6 / 7 px | 101 | `245520aa` |

## What changes during play

Snes9x recorded the same 76,480-frame route from power-on for the control and each cartridge. Five visible lower labels change for 32 frames each. Every changed pixel lies inside the lower name. The top panel, combatants and all other pictures match. As in the original game, the lower four border rows arrive on the second visible frame. The verifier pins both phases separately. The gallery uses full frames and enlarged crops from those recordings.

| Upper action | First visible frame | Last visible frame | Gallery frame |
| --- | ---: | ---: | ---: |
| Headbutt | 66,064 | 66,095 | 66,078 |
| Impale | 68,658 | 68,689 | 68,671 |
| Kick | 69,334 | 69,365 | 69,349 |
| Kick | 70,174 | 70,205 | 70,191 |
| Bite | 70,693 | 70,724 | 70,706 |

All 49,129 opening samples, 19,699 army samples, 54 scheduled pictures and 24,851 subsequent field observations match in event, position, input, party and RNG. The comparison checks all 6,684 boss video buffers and 7,505 full post-frame RAM images. The new name affects 184 transfer samples. The 1,316 temporary WRAM differences are confined to the renderer, interrupt and stack scratch and four tile rows. The last occurs at 70,927. The verifier requires the exact byte differences for the selected width. No later field, outcome or exit changes are allowed.

Additional checks use Nutmeg’s eight Julian item controls and six Sarah, Monika and Ellen routes with Luna and WWWWWWWW. The checks compare 54,517 Julian samples, 40 full WRAM snapshots, 214,590 field observations, 174,000 combat samples and every scheduled screenshot.

## Guard and timing

[Name reader](../asm/nutmeg_ogre.asm) · [Faye branch](../asm/nutmeg_faye.asm) · [Assisted Defend cases](../tests/mesen/nutmeg_ogre.lua)

An early attempt hooked the common name fallback at FF:ECC0. Its pictures looked correct, but the street enemy at FD:1080 reached that path and the first raw memory difference appeared at 53,369. Party state diverged at 54,583. A second approach delayed Lobo before its interrupt. Both were rejected. The tests retain the first failure as a negative control.

The final dispatch at FF:ECBB retains the direct fallback for the street enemy. The low range passes the bank check, then FD:0B80 retains its original Lobo path. Only FD:0B78 at origin 1307, width 3 and actor 1597 enters the new drawing code. Other lower sources reach the original fallback. Faye at FD:1200 takes a separate bank and origin check, then rejoins the original two actor-specific readers. The dispatch tests exhaust every 16-bit source index, the new bank, actor, origin and width gates, and all Faye origins. Gate coverage establishes destinations. Only the measured enemies have clock comparisons.

The code uses verified expansion mirrors at 5E:A5B0–A5CC for Faye and 5E:B030–B0A7 plus 5E:B100–B27F for the larger version of Evil Ogre. It advances over one double-byte Japanese glyph before invoking the original reader, restores the source and cursor, and writes four strips. Splitting the wait around the interrupted draw keeps later samples aligned across all five appearances. The independent [Headbutt and Impale](cinnamon-actions.md) code and art stay unchanged.

Mesen verifies four checkpoint pairs per width, each with 2,800 observations. Evil Ogre, Lobo and both Faye placements have the same master clocks, scanlines and registers at return. The accepted Evil Ogre comparison checks the full 14 KiB transfer buffer and one changed byte of the saved interrupt address. The deliberately wrong actor 15A6 keeps the original Japanese name. Its fallback adds 408 master clocks at the return and 362 at the next draw, on the same scanlines. Subsequent Faye calls, combat observations and visible output agree. These short cases assist display arguments. The gallery and palace outcomes come from the controller-only runs.

## Reproduce locally

Use the original project files, corrected Nutmeg, local archive, Mesen checkpoint and Snes9x replay resources. The helper reuses the verified Nutmeg controls from `work/nutmeg/trial/battle/wide`.

```python
from tools import nutmeg_ogre as n

source = n.CART.read_bytes()
narrow = n.apply(source, wide=False)
roomy = n.apply(source, wide=True)
reports = n.gallery()
```

For a fresh recording, call `n.capture(folder)` on a new absolute path, then `n.gallery(folder)`. Run `python3 -B -m unittest tests.test_nutmeg_ogre` to recheck the stored evidence. Neither variant updates a shared build.
