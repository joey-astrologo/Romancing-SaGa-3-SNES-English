# Freesia · Robin in Yarmouth

[Before and after](../work/freesia/final/index.html) · [Four laugh beats](../work/freesia/beats/index.html)

Katarina sails from Pidona to Yarmouth, interrupts the warehouse drug deal and intervenes at the house. One Snes9x controller tape starts at power-on and runs 39,700 frames through both visits. The private trial uses the original Bold face and the Steam words, including dialect. It leaves the playable build alone.

## Counting the batch

| Script | Steam records | Scope |
|---|---|---|
| 630 | 79169, 79186, 79198, 79234, 79241, 79254, 79256 | Eviction and both menu options |
| 631 | 79295, 79305, 79321, 79329, 79342, 79348, 79354, 79361 | Robin’s full reassurance and exit |
| 633 | 79395, 79405, 79418–79439 in steps of three, 79442, 79459, 79463, 79467, 79471, 79475, 79495, 79507, 79520, 79532, 79538, 79550 | Warehouse, eight first answers, common second answer and four timed laughs |
| BC3, BC4 | 37310, 37315 | House asides for the two speaker groups |
| BC8, BC9 | 37349 | A single Steam record with eight different reactions |

The Cumin ledger already includes 631 and 79295, 79305, 79321 and 79348. The batch covers 40 distinct records in seven scripts. **36 records and six scripts are new candidates**. The new count includes four short “Ha ” records. One dialogue with eight variants counts once when the Steam ID is shared. For the Azalea baseline of 601 records and 219 scripts, accepting only this study would give 637 and 225. The shared ledger remains with the integration owner.

Group selection started with the field candidate queue. The unverified pub pair 634 and 635 remains outside this count. Crossing the pub threshold on the explored route, including after both Robin flags, did not establish that trigger. The native 635 can also end at BC3. Its caller and branch into BC3 remain unchanged. The alternate house aside and both warehouse answers were exercised elsewhere on this route.

## Source and placement

The compiler checks the Japanese byte runs, event boundaries, remaster cells, existing 631 body and the B75/B9E pronoun and verb helpers. It reflows each pause using measured Bold widths. The wide windows use at most four 208 px rows, and the smaller bubbles use three 128 px rows. The 79186 remaster line break has no corresponding SFC opcode. The plea keeps its native empty first row. The 37315 aside keeps the Steam break between sentences.

The choice in 633 combines two Japanese grammatical helpers. English uses an A9 check inside this menu for each complete Steam answer. The original helpers remain in place for other callers. A9 value 6 is Katarina, and 7 is Monika. The Steam tags put Monika first. The native question at BC8 and BC9 shares Japanese words for these roles, but the English reactions differ. No player names are literalized or substituted.

The slot table redirects the seven events into guarded space in bank 42. The intervals below use exclusive ends. The corresponding bits begin at 41:4000 plus the low address divided by eight. A set bit names the opcode byte. The compiler verifies each original mirror, neighboring active slots, empty bits and direct long references. The original 631 block remains intact.

| Reserved | Events | New end |
|---|---|---|
| 42:1870–1BE0 | 631 | 42:1B50 |
| 42:50E0–5480 | BC3, BC4, BC8, BC9 | 42:52CE |
| 42:5490–5A40 | 633 | 42:59F8 |
| 42:5BA0–6000 | 630 | 42:5EE7 |

## Evidence

- Eleven paired runs cover 88,600 frames on each image. Two checkpoint continuations move the cursor down using ordinary controls. Seven other warehouse visits and one house visit change only the A9 voice byte at the checkpoint. Those are assisted tests on Katarina’s character, not additional campaigns.
- All 582 marked blocks occur on recorded routes. Sixty English panels match the Bold pixels across the entire screen, including punctuation and highlighted choices. Separate Mesen sweeps of both images check 3,072 lookup slots and 73,730 marker samples. Only the seven selected rows and the 582 marked positions change.
- The 28 explicit pauses and two choices on the main tape each allow at least 100 frames before the press. Steam 79329 splits the reassurance into four pages. Two extra three-frame A taps begin at 37,840 and 38,140. All other presses match. Map, position, event activity, random counter, play clock, funds and the 1,280 bytes from F000 through F4FF match frame by frame. Party funds finish at 1,800 aurums. The B75/B9E helper calls disappear only inside the warehouse event.
- Field control resumes at 32,006 for intervention and 31,655 for declining at the warehouse. At the house it returns at 39,506 or 39,257. The room animation trails by two video frames after the additional Steam advances. The Azalea frames at 39,630 and 39,700 match Freesia at 39,632 and 39,702 byte for byte. The extra two frames in that diagnostic advance the clock byte F30D by two.
- The joined Iris pilot `dfbed6e4fcf10cf4643ee9600195522f1c7ba2ffd87bf4e9ca47313f5452011a` reproduced the entire Freesia cold trace, both checkpoints and all 36 images byte for byte. No release matrix is claimed here.

## Laugh spacing

A uses five-pixel gaps. The third “a” lacks two columns for 22 frames until the last beat. B changes four offsets and uses an even four-pixel gap for this laugh alone. The three initial beats then draw all their ink on time. Eighteen boundary pictures establish the transitions at frames 28,555, 28,577, 28,599, 28,621 and the final column at 28,622. The separate B replay reproduces the cold schedule and all other panels. Both Mesen sweeps match. Iris uses B. Its four-pixel gap is recorded for the final spacing review. A second complete 11-pair replay of B passed the same ink and return checks. The original A trial remains available for comparison.

| Image | SHA-256 |
|---|---|
| Azalea | `41f0348c7daaf9ccb965db286b0f543cc15425ac01693bf972087b796b1ea197` |
| A | `92000604fd46444f70cfb66aefd87a34a49e38913dfab63c40a11aa43582d0cd` |
| B | `5e5feadb5bb199f3c7a039be4dfedcc85ebcdf1eb070e12ccf1fa65dd16c20ec` |

## Recheck

Run `python3 -B -m unittest tests.test_field_progress tests.test_batch tests.test_event_rebuild tests.test_freesia`. To rebuild the primary report run `python3 -B -m tools.freesia_check`. Fresh recordings need separate empty folders.

```python
from tools import freesia_check as c, freesia_beats as b, iris_pilot
base = c.q.parent()
trial = c.q.build(base)
info = c.q.event(base)
report = c.verify()
assert c.joined(c.q.ROOT / 'joined', iris_pilot.read()) == 39700
assert b.verify() == 4570 and b.verify_edges() == 18
assert b.verify_compact() == 39700
assert c.verify(c.q.ROOT / "compact", compact=True)["marks"] == 582
```

For a fresh pair call `c.t.record(folder, base, trial)`, then `c.verify(folder, base, trial)`. The optional independent spacing comparison uses `b.capture(beats, trial)` and `b.record_edges(beats, trial)` from the verified warehouse checkpoint. Use `c.t.joined(folder, cart)` for the cold tape on any integrated image. Pass `reference=c.q.ROOT/'compact'` to `c.joined` for B.

The pilot started at 04:14 UTC on 26 December. Source selection and controller exploration ran through 04:20. The first compiled trial at 04:22 exposed the Steam tag ordering issue. Cold, branch and integration checks ran through 04:30. The separate spacing test and regressions ran through 04:35, overlapping documentation. The first declined-choice fixture sampled the same idle image twice, which the boot harness correctly rejected. Dropping that duplicate screenshot left the input and return checks unchanged.
