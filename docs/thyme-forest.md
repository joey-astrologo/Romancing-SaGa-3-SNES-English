# Julian's forest items in Thyme

The first Thyme candidate `403d830c` changed when Julian met his next enemy. The isolated cause was the added action-name check at `FA:5E1C` on the low item paths. The revised reader in `e0aae4a2` passes all eight item recordings byte for byte against Basil `7207fcf8`.

## What changed on the first candidate

The Snes9x fixtures supply Julian's equipment and reserve items at frame 9,600. They use controller inputs for the first fight and menu, then let Julian stand still. The initial battle, use of the item, reserve quantity, drops and return to B44 agree on every run. Battle records and the field buffers can share addresses during the reload. The table shows when roaming entities first differ and when a second encounter starts. All times are frames from power-on. A dash means the recording ended first.

| Item | B44 return | First roaming difference | Basil contact | First Thyme contact |
|---|---:|---:|---:|---:|
| Balm | 14,387 | — | — | — |
| Quality Balm | 13,696 | 13,801 | 15,939 | 15,449 |
| Supreme Balm | 13,758 | 14,900 | 15,543 | 15,529 |
| Panacea | 13,517 | 14,663 | 14,954 | 14,850 |
| Depetrifier | 13,486 | — | — | — |
| Faerie Stone | 12,499 | 12,604 | 13,868 | 14,718 |
| Celestial Dust | 13,577 | 13,677 | 15,820 | 15,014 |
| Everfrost Crystal | 13,429 | — | — | — |

Three cases show brief differences while the field reloads. Quality Balm differs at 13623 and 13628–13636, Supreme Balm at 13690, and Celestial Dust at 13509 and 13515. The matching return events follow those intervals. With Celestial Dust the field counter at `$D001` differs again at 13652.

Quality Balm also shows a timing change before the next contact. At 13740 the field counter reads 7 instead of 6. The play clock leads by one tick from 13741, and the sampled word at `$0914` differs by 16 from 13940 during the Equipment sequence. The image adds no change to the randomization routine. The early timing difference still warranted correcting the reader.

## Isolation

The 31 isolation runs check the complete sampled histories, WRAM snapshots, screenshots and event summaries. The graphics bytes alone remain unreachable in the diagnostic builds until their corresponding code redirects run.

| Diagnostic | Item cases | Matches |
|---|---:|---|
| All changes except battle lettering | 8 | Basil |
| Battle lettering on Basil | 8 | First Thyme |
| Width hook only | 5 affected | Basil |
| Name hooks only | 5 affected | First Thyme |
| Only the jump at FA:5E1C | 5 affected | First Thyme |

Extra recordings logged the source and actor registers frame by frame. After consuming Quality Balm, frame 12134 shows `FD:0288` for actor `154C`. Celestial Dust shows `FD:02B0` at 11891. Both have mode 0105 and width 5. The added jump sent these small sources through the longer fallback before reaching the old reader. The revised comparison at `FA:5E64` uses 2861 as the threshold. The small item sources and Knee Split keep their previous path.

## Menu exits

The menu fixture varies two B presses over a 12 by 10 grid for each of three items. Each sample starts at the final press and runs for 1,491 frames. The verifier checks party and bag throughout, plus clock, random cursor, event and position until the first contact. The first schedule also matches its original cold run.

| First Thyme vs Basil | Earlier | Later | Same frame | Neither |
|---|---:|---:|---:|---:|
| Balm | 0 | 0 | 59 | 61 |
| Faerie Stone | 71 | 49 | 0 | 0 |
| Celestial Dust | 61 | 59 | 0 | 0 |

The revised `e0aae4a2` rerun matched all 360 Basil histories byte for byte. Both images recorded the same contact frame in 286 pairs and stayed clear of contact for the full observation window in the other 74. All three compressed sample files also matched. The archived exception checks remain isolated from this stricter comparison.

## Reproduction

`tools.thyme_forest.forest()` verifies the eight initial pairs, isolates the hook, checks the register captures and pins all original recordings. `exits()` verifies the initial 360 comparisons. Both retain the measured exceptions as historical evidence. `aligned()` checks the new eight recordings with a strict equality requirement. `aligned_exits()` applies byte equality to each matching menu sample.

The local diagnostic controls are under `work/thyme-forest`. The regular Basil and Thyme comparisons use `work/basil/synced`, `work/thyme/trial` and `work/thyme/aligned`. Run `python3 -B -m unittest tests.test_thyme_forest` to verify available evidence. To repeat the isolated runs in a fresh directory use the following commands from the project root in Python.

```python
from tools import thyme_forest as c
out=c.ROOT/'repeat'
c.isolate(out)
c.isolate_hooks(out)
c.isolate_low(out)
c.probe(out)
print(c.forest(root=out))
c.aligned_record(out/'aligned')
print(c.aligned(out/'aligned'))
print(c.aligned_exits(root=out/'aligned'))
```
