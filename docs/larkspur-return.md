# Returning to Loanne with Monika

[Compare both audiences](../work/larkspur-return/3fcde91f/index.html) · [Script builder](../tools/larkspur_return.py) · [Earlier cave work](larkspur-rescue.md)

This layer adds three provisional Steam records on Violet f6df97cf. It leaves the existing 4AB and 4AC dark-room passages alone. The trial digest is 3fcde91f757b09bfc9b2168ba3b364ad300ef4253741a950b8298a8e40416a65.

| Party on exit | Event | Steam | English pages | Script, exclusive end |
| --- | --- | --- | ---: | --- |
| Julian and Monika | 4AD | 48001 | 4 | 75:BE80–C083 |
| With the minstrel | 4AE | 48053, 48083 | 4 + 2 | 75:F910–FB49 |

The Japanese scripts use the same words for Mikhail in both visits. Steam gives him different lines depending on the party. The second visit also gives the minstrel a two-page farewell. The complete Japanese scripts, arrival commands, room transitions, tail placement, B37 calls and exit tests must match before installation. Three more A presses advance the extra Steam pages on 4AE. Two more advance 4AD. Each lasts three ticks. The last advance of each original speech stays at the same time. The gallery reuses the first Japanese page when a Steam page has no separate counterpart.

## Controller-only visits

Julian’s controller runs from the map 131 checkpoint at 140,864. Both visits walk through the cave, find Monika in 4A7 and bring her back to map 132. In the first, the two of them return directly to the exit, hit 4AA at 145,863, start 4AD two ticks later and regain control in room 051 at 146,915.

The second walk meets the minstrel again, exercising 4A4 with the actual pair. The controller chooses the ancient tale, leading through 8C1 and 8C0. The party now has three members at 4AA on tick 146,778. The game selects 4AE at 146,780 and returns control at 148,315 in room 051. No actor, gate, timing or battle setup is supplied to either of these visits.

## Alternate entries and name checks

Four assisted comparisons continue the earlier Godwin test through the dark room. As in that test, a flame moves right in test memory and role bytes select the two leads. For the two 4AC paths only, the fixture sets F319 to 3 at the 43:6E78 comparison, then restores the previous byte on the next sample. At the audience the original count is 1. These tests check dispatch and dialogue with an alternate lead. They do not establish a complete field route for Monika.

| Lead | Preceding route | Start | Control returns | Room |
| --- | --- | ---: | ---: | --- |
| Julian | 4AB, 4B0 | 149,178 | 150,228 | 051 |
| Julian | 4AB, 4AC | 149,524 | 151,059 | 051 |
| Monika | 4AB, 4B0, 4B1 | 150,078 | 151,129 | 056 |
| Monika | 4AB, 4AC | 150,424 | 151,960 | 056 |

Eight additional runs change the player’s name bytes at audience entry. Julian uses the live name on both script paths when he leads. In 48001 the SFC also substitutes Monika’s name where Steam says Monika. That word uses her live name when she leads. Local role tests select the normal Bold player compositor or the fixed spelling. The test compares every expected letter against the screenshots, with identical stock and typed names, Luna, I and eight Ws. For final spacing review, the widest solo line advances 190 pixels inside a 208-pixel field. Keep the comma with the live name on its own line. The longest minstrel line advances 115 pixels inside 144.

The full study compares 47,057 samples per image on 14 paths. All 62 English panels match the expected pixels. Position, event, clock, party, inventory, active state, random cursor and final frame agree in each pair. The original temporary WRAM lookups are checked separately. All 162 new marks execute. Mesen verifies 3,072 selector entries and 74,184 reader paths, with 5,605 hits. The two new marker ranges start at 71:B4E0 and 71:BC32.

## Repeat

Run `python3 -B -m unittest discover -s tests -p test_larkspur_return.py`. The player-name tests use saved states one tick before each original audience selection so the candidate always performs the lookup. On a clean workspace with the earlier cave and Godwin states available, `c.u.checkpoints()` generates these six files under `work/larkspur-return/approach`. Keep existing recordings intact.

```python
from tools import larkspur_return_check as c
root = c.s.ROOT/'repeat'
base = c.b.read()
c.u.paired(root,base,c.s.build(base))
c.probes(root,record=True)
print(c.verify(root))
with (root/'index.html').open('x') as out:
    out.write(c.gallery(root))
```

The joined check uses `c.u.record(folder,cart)` and `c.joined(folder,cart,digest)`. The 14 Daisy c475dc0a traces and 76 screens agree with the trial, including the final room for each visit.
