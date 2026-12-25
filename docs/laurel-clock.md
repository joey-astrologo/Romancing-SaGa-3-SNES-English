# Save and Load minute display

[Compare A and B](../work/laurel-clock/index.html) · [Clock edits and recordings](../tools/laurel_clock.py) · [Regression checks](../tests/test_laurel_clock.py)

The [ten-pixel trial](laurel-time.md) keeps the original minute format. This additional comparison renders a zero in the empty tens cell whenever the minutes are below ten. The hour, timer, stored values, count-up logic, separator and blinking behavior stay the same.

| Option | Snes9x real save | Mesen temporary preview | Mesen two-digit check |
| --- | --- | --- | --- |
| A, original minute format | [0:2](../work/laurel-time/fixed/load/load.png) | [10:0](../work/laurel-time/wide/fixed/9510.png) | 99:59 |
| B, two minute digits | [0:02](../work/laurel-clock/B/load/load.png) | [10:00](../work/laurel-clock/B/wide/9510.png) | 99:59 |

Both options use the same high-resolution digit shapes and pitch. B keeps the first minute digit in the same position at all times. The unmodified control for these comparisons is the [corrected Laurel selector](larch-levels.md), SHA-256 beginning `036e4f6d`. A starts with `9abb3cb6`. The complete SHA-256 for B is `79ab64b962ef7e691729b5e949f83c90e3940fcda63a9a8b604cf379d85faed7`. The two private candidates share all C5 code. B replaces the minutes rearrangement at `5D:F070`, extends the Save and Load upload at `5D:F121` and uses `5D:F160–F19F` for a 64-byte zero at the tens offset. Its extra transfer uses VRAM bytes `2500–253F`, adjacent to the 19 existing digit masks.

## Compatibility

Snes9x wrote a first file on Japanese Rev 1 by erasing Katarina's name and pressing the first kana key eight times. The [Japanese Save screen](../work/laurel-clock/legacy/slots.png) shows the name. Snes9x, bsnes and bsnes 2014 Accuracy each loaded this exact file on the control, A and B. Each opened Save again and wrote a separate second file. The old slot and empty third slot remained intact, the selector changed to slot two, and the repeated `51` bytes survived in both names. The full-width name in [A](../work/laurel-clock/snes9x/A/resave/both.png) and [B](../work/laurel-clock/snes9x/B/resave/both.png) uses the native HP and LP layout on the active header and both stored rows. Only the clocks changed in this fallback case.

The same cores also wrote and loaded regular files. The checks compare each alternative to the control on the same core, including byte-for-byte save data, session frame counts, available game state and 138 paired screenshots across four routes. bsnes exposes file SRAM and screenshots for this runner without the additional work RAM state that the other cores return. The three-file Snes9x overwrite sequence also matched A and B.

The Mesen preview matched 2,401 state records and 2,713 monitored draw entries by frame. At 418 sampled frames the party data matched and video memory differed only in the extra zero and expected minute cells. Four Save entries ended forced blank at line 246 on B versus 245 on A, both within vertical blank. Every other observed transition retained its frame, line and value. This comparison covers one eight-character Japanese file on three emulator cores. Hardware and other legacy names remain outside it.

## Reproduction

Use the first command to recheck existing recordings. To repeat from power on, set `root=c.ROOT/'repeat'` and call `c.replay(root)` before verification. Both use the existing A captures in `work/laurel-time`.

```sh
python3 -B - <<'PY'
from tools import laurel_clock as c
root=c.ROOT
print(c.verify(root))
c.gallery(root)
PY
python3 -B -m unittest tests.test_laurel_time tests.test_laurel_clock
```
