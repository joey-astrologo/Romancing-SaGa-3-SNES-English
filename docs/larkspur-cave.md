# The minstrel in Godwin’s cave

[Before and after](../work/larkspur-cave/f78965a1/index.html) · [Script builder](../tools/larkspur_cave.py) · [Earlier Monika trial](larkspur-monika.md)

This study requires the frozen Monika overlay a82adffb on Dianthus. It adds 14 provisional Steam records. The private result is f78965a11cb10e9b95af831e27b1ee3191053f57fc1ee893271b203de2144e0a. It changes five directory entries, the indicated script bytes including one separator per script, and two Cosmos bitmap spans at 71:AF07–AF90 and 74:B6E4–B703. The Japanese source check encodes the remaster text against the cartridge, allowing explicit line-break differences, the pause implied by the end of 4A9 and the original glyph for 古. The English check requires the Steam words, punctuation and pauses.

| Event | Steam records | Script, exclusive end | Visit |
| --- | --- | --- | --- |
| 4A2 | 47216, 47220, 47236 | 75:8FB8–91B2 | Monika alone |
| 4A3 | 47244, 47252, 47266 | 75:91B3–9343 | Julian alone |
| 4A4 | 47274, 47280, 47285 | 75:9344–9406 | Both present |
| 8BD | 17319, 17323, 17325, 17327 | 75:54A0–5543 | Shared offer and menu |
| 4A9 | 47444 | 75:5544–559F | Julian tries to leave |

## Evidence and scope

Five recordings use Julian’s existing cave state directly. The original Loanne walk from the palace continues to the forest and cave checkpoint at 140,864. He tries the exit in one recording. In four others the controller steers past enemies to the minstrel on map 132, talks at 142,414 and either takes the first choice, the second choice, the third choice or B. Two further cases use the same checkpoint with explicit assistance. The Monika case changes F482, F485, F000 and the name bytes at F300. The pair case sets F485 to A0. Both keep the Julian sprite. These prove the alternate script dispatch only. The fixed name in 4A9 uses the verified Monika slot.

The seven paired Snes9x recordings check 15,582 samples per side. The active flag, event IDs, positions, random cursor, party, inventory, funds and clock agree for all samples. Every one of the 258 new block starts is reached. All 39 English panels match the expected Bold pixels and exact choice colors. The recordings compare the terminal pictures including the first handoffs to native 8BF at 143,373 and 8C1 at 143,403. They leave the audio and continuation scripts untouched. No claim is made about later scenes in those branches. The decline and B routes return at 143,430 and 143,374. The early exit returns at 141,016. The selector comparison covers all 3,072 entries and Mesen checks 74,184 reader paths with 4,810 marked starts.

## Deferred polish

Steam has one extra manual advance in both 47220 and 47252. The English controller gives a three-tick A at 142,924. The original remains at its second pause while the English reader sees the third page. All subsequent inputs are shared. On the two-person branch the small lower window would scroll before the joke finished. Reopening it in the native four-row size keeps the entire joke visible, including “Heh...” on its own row. The timed hold is still 66 samples from 142,461 through 142,526. The following manual wait begins at 142,532. Both versions enter the offer at 142,597 and return to the field at 142,918. Opening an extra upper bubble instead had delayed the return by two ticks.

The three choices advance 124, 126 and 89 pixels in the 128-pixel solo window. Keep the exact Steam phrases at normal Bold spacing. The longer choice leaves two pixels of advance and its full ink fits. The answer box appears later while drawing the longer labels. The first selection remains on screen before controller input in all tests. The joint route scrolls just the introductory “Well, anywho...” above the offer after the player reads it.

## Reproduction

Run `python3 -B -m unittest discover -s tests -p test_larkspur_cave.py` against the local evidence. With the prior palace checkpoint available, `c.u.approach(folder,base)` regenerates the cave checkpoint at 140,864. The run module pins both state and WRAM hashes.

```python
from tools import larkspur_cave_check as c
root = c.s.ROOT/'repeat'
base = c.s.parent()
c.u.paired(root,base,c.s.build(base))
c.probes(root,record=True)
print(c.verify(root))
with (root/'index.html').open('x') as report:
    report.write(c.gallery(root))
```

For a combined image run `c.u.record(folder,cart)` followed by `c.joined(folder,cart,digest)`. This checks the installed overlay and compares the full traces, per-frame WRAM digests and screenshots to the English reference.
