# Sycamore saves and clock B

[Approved clock comparison](laurel-clock.md) · [Verifier](../tools/sycamore_saves.py) · [Regression tests](../tests/test_sycamore_saves.py)

The Sycamore Save and Load panels use ten-pixel digits and two-digit minutes. The compatibility checks compare against the existing screenshots from clock B, SHA-256 `79ab64b962ef7e691729b5e949f83c90e3940fcda63a9a8b604cf379d85faed7`. The historical directory tags `juniper` and `elm` identify the older English and current candidate files in the replay harness. The verifier checks the actual cartridge digest for each folder.

## Save matrix

Each of Snes9x, bsnes 2014 Accuracy and bsnes writes a new save on Japanese Rev 1, the earlier Juniper cartridge and Sycamore. The nine saves feed 27 restarts. Each reader opens files from all three writers in both Japanese-to-Sycamore and Sycamore-to-Japanese directions. Each also opens its own Sycamore file and checks both directions between Juniper and Sycamore. The checks compare the actual transferred bytes, the write and read schedules, and the game state where exposed. bsnes supplies file SRAM without the additional work RAM samples.

All 171 screenshots are checked in full. B supplies the current menu, empty slot, first save and Continue views for the matching core. The original Japanese, English and room references remain in use elsewhere. The approved B manifest pins 27 files including the 14 screenshots from the three-file Snes9x overwrite route and its Continue screen.

The overwrite test checks accepting, declining, canceling, writing three distinct files and selecting each on a fresh restart. For files one and two, the earlier A captures establish the cursor positions and character poses. Only their minute cells are replaced with the exact B reference cells. A mixed set loads Katarina, ABC and a Japanese name. The labels, point values, clocks and positions must agree across these imports. A changed pixel must be an actual stroke belonging to the original or new lettering, including inside the name fields. The separate player checks exercise imports on all three cores.

## Verifying animation

Mesen's screenshot call can deliver different phases of the walking portraits, blinking separator and field torch. Two additional captures on approved B record eleven neighboring screenshots per regular sample. The extra observer leaves the controller schedule, temporary stress values, party bytes and game clock unchanged. The verifier requires exact matching on the complete original traces, 4,730 display writes and 418 paired party and video RAM samples. It also checks the original 76 PNGs against a pinned manifest.

For any different screenshot, each changed animation must match an actual B capture within three frames. Replacing the corresponding complete regions with those observed B pixels must reconstruct the entire candidate screen exactly. The test rejects invented pixels in a portrait or the colon, as well as any stray change to a digit or adjacent background.

| Sycamore build | Identical to B at the same sample | Exact nearby B image | Individually witnessed poses |
| --- | ---: | ---: | ---: |
| [First `57f66300`](../work/sycamore-saves/first.json) | 58 | 15 | 3 |
| [Fixed `25ea1421`](../work/sycamore-saves/fixed.json) | 66 | 10 | 0 |
| [Guard `5b5ee6d3`](../work/sycamore-saves/guard.json) | 64 | 11 | 1 |

The primary observer needed independent portrait matches at frame 9,930 on Guard. The second observer captured that exact complete image one and two frames earlier. Both comparisons pass. These are capture differences. The underlying video RAM, beam positions, controller-driven changes and state agree.

## Recheck

Run `python3 -B -m unittest tests.test_sycamore_saves` against the saved local recordings. To reproduce the extra observer independently, call `capture_phases` on a fresh folder and pass its `wide` subfolder to `verify_phases`. Normal verification reads only the existing evidence.

```python
from tools import sycamore_saves as saves, sycamore
d=sycamore.ROOT/'guard'
image=(d/'test.sfc').read_bytes()
jp=saves.r.rom_bytes()
previous=(jp,(saves.r.WORK/'juniper2/test.sfc').read_bytes())
commands=saves.elm.command_preview.builds()[1][1]
print(saves.verify(d/'safety',previous,(jp,image),commands,candidate=sycamore.PUNCT))
print(saves.verify_phases(saves.clock.ROOT/'B/wide',d/'B/wide',candidate=sycamore.PUNCT))
```
