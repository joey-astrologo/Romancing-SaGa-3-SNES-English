# Staying with Muse

[Open the paired Snes9x gallery](../work/pidona-watch/paired/index.html) to compare the first answer at the bedside, the children's reactions and the red earring clue. The scripts run on the original Old Town map.

## Scope

The parent is Jonquil `9853717c`. The private result is `78d4b0f52185436f8640cd0834dd2a34740bd2a13fa721fbe501b3672f89ff9c`. No release files are written by this study.

| Event | Steam lines | New visible lines | Bank 4D, end exclusive | Marks |
|---|---|---:|---|---:|
| 560 | 67270–67363 | 9 | 6310–6694 | 131 |
| 561 | 67381–67450 | 6 | B558–B917 | 166 |

The compiler checks 17 Japanese records against the original script and retains every English word. There are 16 visible records. The answer in 67402 was already English and is byte-identical through its pause. Its previous copy at 43:7BAA remains in place. Record 67393 is an empty wait after 67381. The final pause of 67450 comes from its caller. The proof covers all 297 block starts, 16 explicit English waits, 3,072 selectors and 74,184 cursor probes. The combined bank 4D contains 4,604 block starts.

## Controller and branch checks

All six pairs start with the same controller tape. Both images reproduce the 140,400-frame Thomas walk from power-on, including the original first visit. Five continuations resume the checkpoint at frame 139,572. They set three WRAM bytes at the door to reach the later story visit, changing F4C4 from 00 to 01, F4C5 from 44 to 49 and F489 from 01 to 03. The verifier hashes the full first state against the saved checkpoint plus only those edits.

| Continuation | Evidence |
|---|---|
| remain | Thomas selects the first answer. Event 560 starts at 141,741 and calls 561 at 144,854. The caller resumes at 147,919. Both cartridges return control at 148,306. |
| same | Keep every original press and add the five English page turns. Only B5 and B7 in the party and quest block differ on frames 147,919–147,926 while the final sentence draws. The buttons advance at the same time, with no change to the return frame. |
| slow | Wait 120 extra frames before the reaction and press A five additional times during automatic lines and fades. The timed beats remain intact and control returns 120 frames later. |
| nested | Point the interpreter at the native 568 call at FB:7E2B. It runs 560 and 561, returns through both levels and leaves B7 at E. |
| items | Point the interpreter at the native 56A call at FB:7FAB before entering 561. The unmodified 572 cleanup runs with Thomas's existing inventory. Control returns at 149,059 and B7 is E. |

The two alternate callers are assisted interpreter tests. They establish the call and return behavior with this party. Completing the active dream, acquiring dream items and checking their names require additional routes.

The comparison covers 188,100 frames per cartridge. Map, position, control, RNG, clock and funds match on every frame. Except for the isolated eight-frame flag comparison above, the entire F000–F4FF block matches on each frame. In the primary pair the last page opens seven frames earlier at 147,893 to align the two flag writes. Both versions leave Thomas alone with 2,620 aurums on map 301 at (120,112) and RNG 177. The final image and earlier 67402 picture agree outside the two wall flames.

## Layout and timing

The warning uses four pages, the serum explanation three and the red earring reaction three. These account for the five extra presses. The verifier compares exact Bold pixels in 23 English dialogue images per continuation, 115 images total. The two centered farewell rows have horizontal ink margins of 33/34 and 41/44 pixels in the 144-pixel text area. The final sobs retain the original third row, avoiding an uneven ten-pixel inline gap.

Automatic holds last 66, 100, 66, 66, 130 and 132 frames in both versions. The second hold starts four frames later because of the longer reaction. The shorter next line recovers the four frames before the third hold. Both versions start the last hold at 144,863. No automatic timer operand changes.

## Reproduction

Run `python3 -B -m unittest tests.test_pidona_watch` for the retained paired folder. For a fresh run choose an unused output path. The controller pair and Mesen checks use the local game database and emulator cores.

```python
from tools import pidona_watch_check as c, directory_trial, quince_run

root = c.g.ROOT / 'fresh'
parent = c.j.read()
image = c.g.build(parent)
c.u.paired(root, parent, image)
print(c.verify(root, reference=c.ROOT))
directory_trial.sweep(root, image, [], direct=True)
quince_run.probe(root/'bank', image)
print(c.probes(root))
(root/'index.html').write_text(c.gallery(root))
```
