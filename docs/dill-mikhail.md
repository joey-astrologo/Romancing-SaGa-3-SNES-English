# Mikhail’s two storm scenes

[Dill comparison and edited names](../work/dill/aligned/mikhail/index.html) • [Isolated comparison](../work/dill-mikhail/full/index.html)

Sage retains Japanese in the nighttime orders (844) and in Monika’s arrival the next day (845).
This study translates all eight matching Steam records. Both English versions run from
power-on in Snes9x. The ordinary walk and the slower read use controller input alone.

| Steam | What changes on screen |
|---|---|
| 58937 | Mikhail and Loanne appear in English order. Three rows hold above the moving camp for 244 frames. Four more rows scroll in and hold for 354 frames. |
| 58984 | The guard reports quiet on all fronts. |
| 58990 | Mikhail’s orders span three advances in the native wide box. |
| 59011 | The guard’s reply fits the small box. |
| 59020 | Steam gives Mikhail two parts to the thought. A wide window above him allows one line per advance. The script restores the prior window setting. |
| 59033 | “The next day...” keeps two leading spaces. First ink is at x = 89 and the original automatic hold lasts 130 frames. |
| 59048 | The report keeps the live Monika lookup in “Monika is here!” |
| 59057 | “Monika!?” keeps the cartridge’s extra reaction pause. The second line is “Why? Let her pass.” |

The local database check uses the Japanese bytes from each source record to locate
the original passage unambiguously. It checks the English words, punctuation and pauses
after substituting display names and rewrapping. All 177 added text markers run in the
controller recording. Monika still comes from slot 06 on both calls. The player name
comes from 05 and Loanne from place 08. Separately, assisted checks replace
Mikhail’s spelling at frame 1016 with I, Luna and WWWWWWWW. The last example
finishes drawing the guard’s exclamation point two frames after the ordinary photo,
so the check takes a second capture at 1920. Both the space before Loanne and
the space after Monika measure five pixels. The checks compare 100 visible lines
against the Bold font, including overlapping scroll rows and the separate 845 test.

## Timing and controls

The comparison starts on Sage `ab79bde1`. The 845-only image `015a917e`
keeps gameplay timing through B3B. The last response becomes available one
frame later (5769), with the same advance at 5790. Monika’s first lookup starts
six frames later to account for the translated prefix. The complete study
`ec05d06d` keeps the same input tape, adding reading time to 844. The two title
holds last about 4.1 and 5.9 seconds, with 59 frames between them for the scroll.
The screens in the gallery come from the emulator. No text has been painted over them.

| Event | Sage | Both translated | Offset |
|---|---:|---:|---:|
| 848 | 1969 | 2300 | +331 |
| 849 | 3340 | 3672 | +332 |
| 845 | 5109 | 5441 | +332 |
| 852 | 6060 | 6390 | +330 |
| 858 | 7674 | 8004 | +330 |
| 85A | 9197 | 9527 | +330 |
| B3B | 10512 | 10842 | +330 |

All 344 ordered changes to event, hero, map, position, activity, depth, random cursor
and the sampled party/flag region agree. In that last check the play clock is counted
separately. From 852 the clock differs by 329 ticks, and 28 samples of the text cursor
differ within 852. The final discrepancy is at Sage frame 6731. At the 330-frame
offset, 21 supply-scene pictures and the late gameplay picture at 11530 are identical
to the Sage recordings.

A slower controller test suppresses four automatic A pulses for each of ten pauses.
It reaches 852 at 7590. One late A pulse at tick 3119 does not advance the final
thought until the following pulse at 3149. A separate reproduction leaves the last
thought on screen and applies those two pulses on Sage and English. Both leave
the wait at 3151. The evidence establishes matching behavior for this case. It
does not identify which internal routine gates that input.

## Combined timing regression

The [earlier combined image](../work/dill/wide/mikhail/index.html) passed this
Mikhail route. On Thomas’s route it introduced a timing change in the shared
name reader. Thomas never enters 844 or 845. His first changed WRAM sample
was the first letter of his name in 84B at 6863. The first difference in clock
was at 25655, followed by B42 one frame early and a different random cursor
at 38700. Aurums diverged at 40205 and the route took a different map at 53581.
A story-only control reproduced these changes.

Restoring the old jump at 5D:33C3 alone matched all 26,050 samples in the
short isolation run. Compensating for the extra test on a miss restored Thomas’s
route to the first B5E name. Timing B5E as well preserved the next section through
the first B4B name. Dill `b617e791` also preserves B4B timing. It matches every
one of the 137,415 Sage Thomas samples, including each full WRAM hash, saved
memory snapshots and the last frame. To compare the private diagnostic runs,
use `python3 -B work/dill-thomas/verify.py`.

## Cartridge and repeatability

The programs occupy bank 53 from 9360 to 975B and 975C to 9860, with exclusive
script limits and a zero byte after each. The guard checks the original slots,
the mirrored destination bytes, existing event allocations and candidate long
references. The first-depth fallback hooks are at 5D:7AB1 and 5D:7AF5.
The reader, limits, lookup table and masks occupy parts of 67:4400–497F.
Checks include the script limit, event, return address, name length and actual
name bytes. Misses resume at 54:212A and EF:87C0. Integrators collect the
`edits` and `marks` from `event(base,both=True)`, then use `dill_layout.expand`
once for the combined high bank 53 marker table.

From the project root, run `python3 -B -m unittest tests.test_dill_mikhail`.
The following creates fresh private controls and recordings when the corresponding
directories do not already exist. For saved recordings use just the build,
verification and gallery calls.

```python
from tools import dill_mikhail as m
base = m.s.read()
image = m.build(base, both=True)
root = m.ROOT / 'full'
m.controls()
m.record(root, image)
print(m.verify(root, image))
print(m.gallery(root))
```
