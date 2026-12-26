# Khalid invites Sarah to Lance

[Before and after](../work/larkspur-lance/f5227216/index.html) covers the nine Steam records in 485 and 486. The standalone overlay uses Flax 644a4cda. It leaves Thomas’s [conversation with Sarah](larkspur-table.md) and [the ordinary pub](larkspur-pub.md) available as independent overlays.

## Choice and party

The controller resumes from the Cumin Khalid checkpoint at 76,994, before approaching Ellen. Walk around the table with Down 68, Left 61, Up 59 and Right 27. Wait 10 ticks and speak to Sarah from her left. The game enters 482 on 77,221 and 485 on 77,223. The choice becomes active on 77,536, including with an eight-letter name. Each of the following outcomes was compared on five name pairs. Only the default spelling uses the unchanged checkpoint. The other four change eight name bytes once.

| Input | Route and result | Control returns |
| --- | --- | ---: |
| A | 486, then two recruitments. Ellen occupies slot 2 and Sarah slot 3. | 78,631 |
| Down, A | 485, both sisters stay. | 77,851 |
| B, Down, A | The original menu ignores B. The offer stays open until the second row is confirmed. | 77,905 |

The offer matches Steam 50179, 50190, 50197, 50199 and 50205. Steam 50212, 50221, 50225 and 50238 cover the reply. The final “Definitely!” has its own manual pause. This adds an A press at 78,445–447 to the acceptance recording only. Both recruitment operations use the original tail. Each route matches the control in event order, position, party, inventory, RNG cursor and exit tick. The remaining 58 or 62 pixels in the last image are fire and light phases matching independent recordings in the same pub.

## Spacing and storage

The final line “Matriarch Mausoleum is.” uses all eight blocks at 128 pixels. The panel has another 16 pixels before its edge. Keep the entire name together and check the breaks before “goodbye.” and “a visit.” at final polish. Khalid’s live name uses the existing Cosmos template at both mentions. All 90 panels match expected Bold lettering and selection colors.

The private SHA-256 is f52272163a9c0790e555fa4b6142df284c2d6bd295d974fed9d4538e5460109f. The scripts use 75:BA40–BCDC and add 121 marks in 71:B458–B4AB. Mesen checks 3,072 slots and 74,184 bitmap paths. Snes9x compares 19,590 samples on each side.

Run python3 -B -m unittest discover -s tests -p test_larkspur_lance.py. Replay with the Cumin and Larkspur table evidence present.

```python
from tools import larkspur_lance_check as c
base = c.b.read()
root = c.s.ROOT/'repeat'
c.u.paired(root,base,c.s.build(base))
c.probes(root,record=True)
print(c.verify(root))
with (root/'index.html').open('x') as report:
    report.write(c.gallery(root))
```

For a combined trial, call c.u.record(folder, cart) then c.joined(folder, cart, digest). Each trace, screenshot, spelling and party record must match the standalone English reference.
