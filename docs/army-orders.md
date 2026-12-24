# Orders after the goblin report

[Before and after](../work/camp-radom/index.html) · [Replay results](../work/camp-radom/results.json) · [Trial](../tools/army_orders.py) · [Tests](../tests/test_army_orders.py)

On Khalid’s opening route, talking to the soldier at the right of map 262 leads to event AAC. It opens the standard four-row menu in 95F. The trial translates six messages on the private Inventory fixture `79940133` and yields `e68889666faeffcca034b1de8b74282d8cab3f2321a32c5ced9f91bc4e7d2088`. The heading choice is independent of this trial.

| Event | Steam line | Japanese start | English |
|---|---:|---|---|
| AAC | 18759 | FC:A596 | Orders, sir! |
| 95F | 55976 | FC:703F | Commence Battle |
| 95F | 55978 | FC:704D | Battle Prep |
| 95F | 55980 | FC:705B | Sitrep |
| 95F | 55982 | FC:706A | Standby |
| AAC | 18795 | FC:A5E6 | A goblin army advances on us this day. The second screen gives both army strengths and the complete reassurance. |

The compiler verifies both Steam languages, including the Japanese commands and line endings. The third option uses the visible characters 況 and 説 for unmapped codes 21C3 and 213D. Several Japanese choices read ちょっと待て. The order, surrounding labels and return to AAC identify Steam’s `combts0` row 55982. No names are encoded in these messages. All four SFC option rows retain the five-space indent. The first letter falls at x97 and the longest row ends at x186. The report keeps the additional Steam pause after its first sentence. Its second page fits four rows and preserves both army sizes.

## Evidence

Two controller schedules run from the title screen in Snes9x. Both finish the Sinon forest and camp, then walk down for 40 frames, right for 26 and speak to the soldier. The first choice is available at 28139. The short route chooses Battle Prep and enters AAD at 28281. The long route tests Standby, Sitrep, B to cancel and Commence Battle. It enters 85B at 30137. The English report gets one extra A pulse for the extra pause. The other inputs match.

Across 55,014 paired frame samples the event, map, coordinates, activity, depth, choice, party and inventory region and RNG cursor matched. During each menu draw, the partial row count differs for five frames while the longer first row and shorter third and fourth rows render. Both versions reach the selection loop on the same frames. The checker compares complete white and highlighted lettering on nine panels. The idle, tactics and formation screenshots match byte for byte. The native tactics and formation interfaces remain Japanese.

An earlier trial at `530d98bf` let the choices become active two frames early. Sixteen pixels in the flashing formation arrow differed in tint. One skip after the greeting and two after Standby restored the input frames and arrow phase. The earlier trial can be rebuilt with `settle=False`.

The 95F rows are shared with nine additional callers. The compiler confirms the original call and destination tables in AB1, AB4, AB9, ABC, ABE, AC1, AC3, AC5 and AC8. Those nine routes and the later Godwin briefing in 85D have no gameplay proof here. The original AAC flag and selection tables remain intact.

## Storage and recheck

The two script intervals, end excluded, are 53:2000–2170 and 53:2400–2467. The 77 new glyph positions in the existing bank 53 bitmap occupy bytes within 54:0400–048B. A Mesen sweep checked all 3,072 selectors and 229,379 dispatches, including the 1,068 earlier Sinon glyphs and inactive modes. Other than these scripts, the bitmap, the two directory entries and the two checksum pairs, the cartridge is unchanged.

Run `python3 -B -m unittest tests.test_army_orders`. With the local paired cartridge files and captures, recheck using the following.

```python
from tools import army_orders as a, tavern_84c_join as j
base = j.images()[1]
trial = a.build(base)
report = a.verify(a.ROOT, base, trial)
```

For fresh recordings use `a.record_all(folder, base, trial)` in a new directory, then `a.write(folder, base, trial)`. A combined trial may supply an explicit full SHA-256 digest to `a.record(folder / "settled", image, route, candidate=digest)` and `a.verify_pair(folder, route, a.compile_events(base), candidate=digest)`. The latter compares to the paired parent controls in `folder / "parent"`. The two routes are `prep` and `battle`.
