# Thomas visits Sarah at the Brewing Loanne

[Before and after](../work/larkspur-table/1b30d496/index.html) shows the full conversation and four name variants. This private 484 overlay applies to Flax 644a4cda. It uses a separate script region from [the pub patrons](larkspur-pub.md).

## Route and coverage

The Thomas walk shares the first 114,800 buttons with the Flax route to Gon. That route goes straight through 43D to 4C2 and skips the pub. The alternative [Cumin walk](cumin-walk.md) enters the pub. This test resumes that exact controller checkpoint on map 05A at 115,530. Going around the table reaches Sarah via 482 on 115,690 and 484 on 115,691. Use Down 18, Left 52, Up 69, Right 14 and five idle ticks before A. The recording named Luna retains the keyboard name entered on the controller walk. Only the four spelling probes replace name bytes at the checkpoint.

The 21 Steam records in this conversation include 19 with words or name references plus two pause-only records, 50081 and 50085. English text and every manual pause match the database. The SFC adds 私 before だって in 50053. English omits the Japanese reference to the leader in that sentence, as in Steam. The fixed Sarah and Pidona names come from the same character and location slots. The remaining three English leader references use the existing live substitution. All five names fit without reduced tracking. Stock Thomas and keyboard Thomas give identical images.

| Steam lines | Speaker | Manual advances |
| --- | --- | ---: |
| 50016, 50028, 50040 | Thomas, Sarah, Ellen | 3 |
| 50053 | Sarah | 3 |
| 50073, 50077, 50079, 50081, 50083, 50085, 50087, 50100 | Ellen | 5 |
| 50111, 50117 | Sarah, Thomas | 4 |
| 50128, 50133, 50135, 50138, 50142 | Sarah | 2 |
| 50146, 50160 | Thomas, Sarah | 6 |

## Readability and timing

The argument in Japanese spaces out individual characters with six 2B 08 waits. The translation keeps all six delays at row boundaries across Ellen’s four sentences. The four 2B 20 hesitations run after the first three rows of Sarah’s explanation and after the name Pidona in the next panel. The 2B 40 exit sequence and the party commands are copied. The six extra Steam advances are three-tick A presses starting at 117,118, 117,278, 118,938, 119,418, 119,578 and 119,738. Positions, event IDs, party and quest bytes, timer, RNG cursor and return to play match across each pair. The B39, B3A and B3B handoff starts at 120,070. Sarah is in the second party slot when control returns at 120,082.

For final polish, review the automatically advancing page at 118,626. Sarah says “I wish I knew. I just... / want to see more / of the world, you know?” over three successive rows. The panel retains the final row for 66 samples, from 118,614 through 118,679, before the next timed phrase. No extra press is required there. The widest row measures 126 pixels within the 128-pixel eight-block budget. Short names leave the remaining line blank. The revised breaks keep “run back crying,” “reasonable woman.” and “come around.” together.

## Checks and reproduction

The standalone digest is 1b30d49698b000fd92e972f67565d9d85065ad5d501570d06e2d853ea65b272f. The only additions are the slot at 41:1694, the script including its lookahead byte at 75:C2A0–C96F and bitmap bytes 71:B564–B63D. All 327 new marks are read. Mesen checks all 3,072 selectors and 74,184 bank probes. The five Snes9x pairs cover 24,590 samples per cartridge and 120 rendered English panels checked against Bold. The 58 or 62 changed pixels at the end match light and fire phases in a separate native recording, captured with the same controller trace. The party and the controller resume on the original tick.

Run python3 -B -m unittest discover -s tests -p test_larkspur_table.py. To capture again with fresh paths and the existing Thomas checkpoint, run the following in Python.

```python
from tools import larkspur_table_check as c
base = c.b.read()
cart = c.s.build(base)
root = c.s.ROOT/'repeat'
c.u.paired(root,base,cart)
c.u.capture(root/'lamps',base,'lamps',en=False)
c.probes(root,record=True)
print(c.verify(root))
with (root/'index.html').open('x') as report:
    report.write(c.gallery(root))
```

For combined validation, call c.u.record(folder, cart) and c.joined(folder, cart, digest) to compare each full trace and all 125 pictures with the standalone reference.
