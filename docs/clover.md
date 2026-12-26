# Katarina explores Loanne

[Before and after](../work/clover-palace/paired/index.html) · [Measurements](../work/clover-palace/paired/results.json) · [Mallow](mallow.md)

Clover adds Steam 62420, 63087, 63094 and 63099 in 402 and 415–417. All four Japanese records match the SFC text byte for byte after the native window commands. The English uses the Steam words, punctuation and capitalization. The locked door wraps after “seems”. The first greeting keeps the blank row and indentation. The longer shout uses all nine text cells on one line. The emulator trial reaches 580 records in 209 scripts. Katarina’s throne reply was already counted in Mallow.

## Four walks from power-on

Snes9x starts each walk with fresh SRAM. Katarina leaves her room after the chancellor’s visit. No memory edits are needed for these routes. Each pair agrees on the controller tape, map, position, event activity, party, clock, random cursor, wait boundaries and the next screenshot after the conversation.

| Route | Earlier version | Event | Ready | Press | Control returns |
| --- | --- | --- | ---: | ---: | ---: |
| Corridor, east door | Mallow | 402 | 8,950 | 9,047 | 9,053 |
| Same walk, guard | Mallow | 415 | 9,188 | 9,289 | 9,295 |
| Same walk, west door | Mallow | 402 | 9,432 | 9,539 | 9,545 |
| Throne | Salsify | 909 | 10,266 | 10,366 | 10,372 |
| Table | Salsify | 415 | 10,167 | 10,352 | 10,358 |
| Stairs | Salsify | 415 | 10,279 | 10,460 | 10,466 |

The first walk continues through 401, 40D and into the rescue in 412. The other three take the northeast stairs from map 256 to 255. From there, head west to the double doors and enter 258 to find the throne. The original game calls 908 on frame 10,242 and switches to 909 on the next frame. The natural story bytes at F484–F485 are 00 FC. Both versions begin the eight-pixel step back on 10,268. Using Salsify for this comparison shows the original Japanese before Mallow. The guard by the table is in 25B and the guard at the lower stairs is in 255.

The four walks total 43,997 frames per side. They remain separate from Cumin’s eight-opening recordings. The throne visit confirms normal access to 909. Monika’s 90A and Mikhail’s 90B visits still need ordinary routes.

## Additional tests

Twelve pairs begin at frame 8,270 and cover 11,666 frames per side. Six use the original doors and guard with two button schedules. The other six change only the corridor guard’s dialogue byte at DA93 on frame 8,716. Steam 63094 is ready one frame earlier and 63099 two frames later. All three button schedules per line release movement on the original frame. Their normal callers remain unknown.

All 13 Mallow checkpoint visits reproduced the prior recordings over 6,729 frames. Of 3,072 event lookups and 229,379 marker results, only four slots and 38 markers changed. The scripts occupy 53AC38–53ACF6 including separators. The trial SHA-256 is `5d59a5b0d5e52dcbbec788bf31ed51cb454269a8aff3d24ba75db560fbbe6010`. It inherits both provisional Sorrel layouts.

## Reproduction

Run `python3 -B -m tools.clover_check` to verify the local recordings and refresh the report. Run `python3 -B -m unittest tests.test_clover` for the negative checks. To capture again with the prior images and controller recordings, use a fresh folder.

```python
from tools import clover_run as run
root = run.c.ROOT / "replay"
run.record(root)
run.branches(root)
run.floors(root)
run.earlier(root)
```
