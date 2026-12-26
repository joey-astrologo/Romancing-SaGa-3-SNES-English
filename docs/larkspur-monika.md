# Monika asks permission to leave Loanne

[Before and after](../work/larkspur-monika/a82adffb/index.html) · [Script builder](../tools/larkspur_monika.py) · [Earlier forest study](larkspur-forest.md)

This private trial adds eight provisional Steam records on Dianthus 7e842e8f. The new records are 51181, 51186, 51193, 51205, 51210 and 51213 in 423, plus 47142 and 47152 in 4A0. The earlier English “Baron!” from 47145 keeps its original encoded blocks and pause. The source check reconstructs the two Japanese scripts, compares them with their SFC ranges and checks the English wording against the local Steam cells.

## How the callers were tested

All visits start at Julian’s palace entrance checkpoint at 137,457. His ordinary walk reaches 43B, 49F and 4A1. This path, repeated with four additional name spellings, gives five controls. Their full Snes9x field traces, including WRAM digests, and all their screenshots match on both cartridges.

The other five use the earlier Monika role fixture. The fixture sets the speaker at DA92 to 422, the two role bytes at F482 and F485 to 00 and C0, the lead ID at F000 to 06, and the eight name bytes at F300. The old palace sprites remain visible. These cases establish the behavior of the 422 → 423 → 49F → 4A0 branch after the role assignment. They do not establish a walk from a normal Monika opening.

| Tick | Observation |
| ---: | --- |
| 137,758 | Both enter 423 and ask permission. |
| 138,314–316 | The English recording omits one A press. Steam joins the two Japanese pages about the escort. |
| 139,219 | The original 49F conversation starts on both cartridges. |
| 140,989 | The forest returns to the final 32 04 A0 instruction in 423. The last event ID still reads 49F. The verifier checks FB:1299 and 75:89E2 with their respective bounds. |
| 140,990 | Both enter 4A0 and take the same route to the cave. |
| 142,386 | Control returns. The same movement ends in map 133 at (152, 216). |

The 10 paired visits compare 42,935 samples on each cartridge and 60 sets of expected Bold pixels. Event sequence, party, inventory, movement, clock, funds, random cursor and active state agree throughout. The comparison permits the original temporary name calls through WRAM. The fixed references to Sir Julian are drawn from his Steam slot. The cave warning uses the live player name. Stock and typed Monika give identical screenshots. I, Luna and eight Ws also fit. English text can finish drawing at a different time, including 11 ticks later for the last reply in 423. All subsequent advances use the same tape.

## Placement and storage

Review the final line “palace for a short time?” at polish. It advances 128 pixels in the original narrow window. Keep “Sir Julian” together in 51193 and the period with the name in 47152. The original punctuation and lowercase quoted “sir.” are retained. The words of both final cave sentences fit two rows each in the original wide panel.

The SHA-256 is a82adffbf5d961f58f305e1ee109fec78e9ee65dbc840dde89213eb642df90e4. Script 423 uses 75:87B0–89E5 and 4A0 uses 75:89E6–8B09. The bitmap occupies 71:AE06–AE71. The original 43:7F5E–7FDF copy of 4A0 and its three marker bits stay intact. The guard checks them before it replaces the directory entry. Mesen verifies all 3,072 selectors and 74,184 Cosmos paths. All 158 block starts appear in each assisted recording.

## Repeat the checks

Run `python3 -B -m unittest discover -s tests -p test_larkspur_monika.py` with the prior quarters checkpoint available. A new paired replay can use a fresh directory.

```python
from tools import larkspur_monika_check as c
root = c.s.ROOT/'repeat'
base = c.b.read()
c.u.paired(root,base,c.s.build(base))
c.probes(root,record=True)
print(c.verify(root))
with (root/'index.html').open('x') as report:
    report.write(c.gallery(root))
```

For a combined candidate call `c.u.record(folder,cart)` and then `c.joined(folder,cart,digest)`. This checks the ten full candidate traces and pictures against the standalone English visits. Keep the eight older forest visits on the no-Monika control because they still expect the bank 43 entry.
