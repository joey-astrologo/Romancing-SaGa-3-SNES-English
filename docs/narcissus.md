# Narcissus — restored palace commands

**Private trial, December 25, 2026.** The ordinary palace lists already showed English. Selecting Defend with L and backing out with B restored the highlighted line from a separate source. Repeating the action could turn an entire list back into Japanese. The [paired gallery](../work/narcissus/final/index.html) shows each highlighted position at the same frame on both images.

| Opening | Character and turn | Commands restored |
| --- | --- | --- |
| Katarina | Mikhail third | Estoc, Lightspeed, Snake Shot |
| Khalid | Mikhail second | Estoc, Lightspeed, Snake Shot, Feint |
| Khalid | Katarina third, first form | Masquerade, Lightspeed, Alarm |
| Khalid | Katarina third, second form | Masquerade, Moulin Rouge |
| Khalid | Same, after learning Blunt Strike | Masquerade, Blunt Strike, Moulin Rouge |

Eight English titles use nine distinct item and skill records. The two forms of Masquerade have separate source offsets. The builder checks the local Steam English and matching Japanese and native record bytes for every source in `rs3.sqlite`. It uses the existing Bold masks at the same origin, with unchanged costs, spacing and panel widths. No new editorial or alignment choices were needed.

## Image and behavior

* Parent Jasmine `653e5f2f17d5e1266b32506dd2028e8e268e07faf548048acaac268148e62da7`.
* Trial `4da3032a0ede773be9ce328d4a25c13cfc523274b0f78db475db9d8da58fb882`.
* The new 256-word lookup at 68:6B00–6CFF and 13 records plus a terminator at 68:9A20–9B0D use guarded mirror space. The builder checks the original bytes, the associated lower mirror, direct long references and the project event directory. No original mask storage changes.
* 68:7208–7210 selects the cancellation table and masks off the high bit. Zero returns to the native path. Positive offsets select the new entries and the five previous Jasmine entries retain their high bit and their original records. The selected row still checks event B4A, bank FD, full pointer, actor, origin, width and length.
* 68:724B changes the existing mismatch branch to try the next record of the same skill when the origin differs. Moulin Rouge moves down a line after learning Blunt Strike. An initial trial missed this second position. The assisted transfer check caught it and now covers both rows.
* Separate wait counts preserve the observed return frames. An earlier relocated reader left a transient stack difference on previous Jasmine cancellations. This version keeps the reader address, the ordinary draw delay table and the Caraway hook intact.

## Evidence and limits

The Snes9x comparisons cover 16,854 frames with identical inputs from recorded opening checkpoints. All 2,095 changed pictures are confined to restored titles. The verifier reconstructs the Bold ink and outline on each changed eight-pixel strip and requires all surrounding pixels to match. It checks every party, event and random-cursor field on the five tapes, including the 1,800 frames of A presses after each sequence. The complete recordings are pinned, including temporary graphics state. Besides the expected two-unit draw origin shift while staging, one native text pointer at Katarina frame 23,607 differed by four bytes with identical pictures and route fields.

The ordinary cold opening routes kept their earlier 19,586-frame evidence. Both Jasmine L/B cancellation sequences matched their complete pinned captures, including all ten restored rows. These regressions are separate from the five new controller comparisons.

The 22 assisted Mesen fixtures set draw parameters for one call from a checkpoint. They verify the entire 5,120-byte staging region before and after, registers, stack pointer and timing. All 15 matched rows return on their original frame and scanline within 54 master clocks. Wrong actor, bank, width, position, event, length and source alias all retain the original output and register values, with up to 1,042 additional master clocks and one scanline. Unknown routes and physical hardware remain untested.

## Reproduction

Run from the project root with `PYTHONPATH=. python3 -B`. Use a fresh folder to keep the previous evidence.

```python
from tools import narcissus as n, narcissus_run as run, narcissus_check as review

trial = n.apply(n.parent())
pilot = n.j.pilot.read()
assert trial == n.yew.join(pilot, pilot, n.combined(pilot))
root = n.ROOT / "recheck"
run.record(root)
review.publish(root)
```

For a combined image already containing Jasmine, call `n.apply(image)`. When starting from the Iris pilot, use `n.combined(pilot)` in place of Jasmine's edit list. The latter merges the two changes within the earlier Jasmine routine. Verify the retained private recordings using `review.verify()`. Run the focused suite with `PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_narcissus.py'`.
