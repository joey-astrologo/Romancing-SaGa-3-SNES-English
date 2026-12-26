# Julian escorts Monika

[Before and after](../work/larkspur-guardian/c470f25f/index.html) · [Builder](../tools/larkspur_guardian.py) · [Controller tapes](../tools/larkspur_guardian_run.py) · [Verification](../tools/larkspur_guardian_check.py)

This private layer adds five provisional Steam records to Hyssop ec788a41. The trial is `c470f25f9ec94ef328e2500a93fd460bde4f785241da15dcd9d90d57c79b9881`. It uses two free spans of bank 73 and the corresponding bank 72 marker bytes. All four prior native entries had empty direct selectors.

| Event | Steam | 73 bounds, exclusive end | Reading and layout |
| --- | --- | --- | --- |
| 429 | 51691 | 2AFD–2B7E | Monika and Zweig come from their confirmed slots. Mikhail gives Julian his orders. |
| 427 | 51627 | 29B0–2AFC | Both leads see the full farewell in one wide window with the original advance. |
| 4B4 | 48167, 48187 | 2470–280C | Monika talks about the map, then asks Julian what is wrong. His name stays live. |
| 4B9 | 48303 | 2B7F–2BF0 | The earlier cargo conversation returns to the correct room and Julian hears a noise. |

The normal Julian walk resumes the previous cave state at 140,864, rescues Monika and walks from the audience to her brother. From the new checkpoint at 149,180, the controller reaches Mikhail in 418, 419, 428 and 429. The farewell starts at 149,405. Control returns at 152,110. The upstairs visit to 4B4 runs from 154,146 through 155,345. Returning down the stairs runs 4B9 and 4BA. The controller moves again at 158,316. Four more visits replace just the eight name bytes in test memory at the cabin door. Stock and typed Julian agree. The shortest spelling and eight Ws retain their punctuation.

## Shared farewell and timing

Monika’s path reuses the prior role and flame fixture. Her 426 caller leaves the narrow 4D preset active. Julian’s caller already has a wide field. The new 4F1D immediately before 427’s speaker instruction selects the same wide window on both paths. A preliminary trial without this command scrolled the first line away on Monika’s side. Keep the local preset and both callers in regression coverage. The farewell joins the two Steam sentences without adding its second pause. All text stays visible until A.

In the earlier rapid A tape, one tap begins at 159,564. The original Japanese wait opens at 159,549. Translation is still drawing the final two blocks when that tap starts, so the next tap at 159,594 advances it. Control returns 28 ticks later. The first stair trigger still starts at 163,255 and the second starts eight ticks later. On arrival only F30D differs in the party region, by two units. Both runs end in map 238 at (240,304), with RNG 883 and 2,112 aurums. The normal comparison omits the single early tap on both cartridges. The next A advances both, with matching timings, movements and party throughout. These two independent controls are retained in the report data.

The final spoken line on Julian’s route takes four extra render ticks. For 38 samples from 158,040 only F30D differs in the party region. Each hash reconstructs from the final party block and its own recorded clock. The arrival, return to control and field picture agree. All 199 new text blocks execute. Six routes compare 33,379 frame samples per cartridge with 22 checked text panels. Mesen checks 147,912 routing probes and 3,072 selectors. The 7,069 legacy bank 75 marks stay identical.

For polish, the reported map line stays on screen through the 2B 40 timed break. “...What's wrong,” continues on the same row to keep the complete page visible until the next advance. The following live-name row reaches 202 of 224 pixels with eight Ws. Review the distance after “visited.” and the last two rows for short names.

## Replay

Run `python3 -B -m unittest discover -s tests -p test_larkspur_guardian.py`. On a fresh workspace with the original cave and ship fixtures available, call `u.approach(s.FINAL,base)` first. To repeat on a new path:

```python
from tools import larkspur_guardian_check as q, larkspur_pool_run as cpu
s,u = q.s,q.u
base = s.parent.read()
trial = s.build(base)
root = s.ROOT/'repeat'
u.approach(root,base)
for key,cart in [('control',base),('trial',trial)]:
    u.record(root/key,cart)
    u.farewell(root/'fast'/key,cart,fast=True)
cpu.probe(root/'routing',trial)
print(q.verify(root),q.fast(root))
with (root/'index.html').open('x') as page:
    page.write(q.gallery(root))
```

For cumulative candidates use `u.record(folder,cart)` followed by `q.joined(folder,cart,digest)` to compare all 35 pictures and full state traces.
