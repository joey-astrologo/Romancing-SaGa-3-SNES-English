# Julian visits Monika’s quarters

[Paired Snes9x pictures](../work/larkspur-quarters/07f8d794/index.html) · [Builder](../tools/larkspur_quarters.py) · [Controller paths](../tools/larkspur_quarters_run.py)

The Delphinium overlay adds eight provisional Steam records across five scripts. It starts with Julian’s palace checkpoint at 135,253. Both versions replay 2,214 samples to reach the same saved state at 137,457 in map 056. The same room contains the east attendant and Monika to the west.

| Event | Steam | How it was reached | Verified result |
| --- | --- | --- | --- |
| 44F | 52444 | Ordinary walk to the east attendant | Return at 138,115 |
| 43B | 52111 | Ordinary walk to Monika | 49F at 137,957, then 4A1 at 139,710 |
| 439 | 52087 | Set the Mikhail role at F482 and F484 | Return at 138,140 |
| 43A | 52105 | Test story flag F4AA = 64 | Return at 137,960 |
| 43C | 52126, 52138, 52148, 52158 | Test F4AA = 84 | Monika joins Julian, control returns in map 05F at 139,176 |

The first two routes use only the controller. Another 16 pairs set role or story flags or substitute eight player-name bytes at the door. These include the unchanged 450 greeting. The Japanese text and the Steam slot data confirm the title and name in “Lady Monika’s quarters.” Its branch excludes a Monika lead. Julian’s two vocatives in 43C use live name templates, including a comma immediately after his name. Stock Julian, typed Julian, I, Luna and eight Ws are checked in 43A, 43B and 43C.

## Timing and polishing notes

The guard and the rest advice each have an additional Steam pause. The trials add three ticks of A beginning at 137,929 and 137,954 respectively. Julian’s offer to escape has two English pages for the original three, so it omits A at 138,874–876. In this conversation the first 64-unit pause still separates the request and answer. All other controller samples agree. Story, map, position, activity, inventory, clock and RNG match throughout 28,246 paired samples. The 49 translated test panels match the expected Bold pixels. The later 49F and 4A1 scenes are unchanged here.

The invitation fits one wide, four-row window. Its longest line is 187 pixels. Keep “Would” at the end of line three to preserve that single manual wait. Review the division after “now” in 439 and after “what choice” in 43C when polishing. The latter leaves room for eight Ws. Steam’s split across Julian’s ellipsis and question is retained.

The trial SHA-256 is 07f8d7944ff2c406b373e75010179621d9fb275ae611aa13198912a8f89a9af8. The scripts use 75:6A88–6CF9 and 75:6F70–721A inclusive. The original selector controls and timed scene tails are retained. Mesen verifies 3,072 selectors and 74,184 Cosmos probes. All 231 new marks are reached in Snes9x.

Run `python3 -B -m unittest discover -s tests -p test_larkspur_quarters.py` with the local evidence. Repeat in a fresh directory as follows.

```python
from tools import larkspur_quarters_check as c
root = c.s.ROOT/'repeat'
base = c.b.read()
c.u.paired(root,base,c.s.build(base))
c.probes(root,record=True)
print(c.verify(root))
with (root/'index.html').open('x') as report:
    report.write(c.gallery(root))
```

On a combined candidate use `c.u.record(folder,cart)` then `c.joined(folder,cart,digest)`. The full English traces and all captured images must match.
