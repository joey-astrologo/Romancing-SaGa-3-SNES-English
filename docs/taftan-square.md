# Loanne square and the Mt. Taftan rumor

[Before and after](../work/taftan-square/paired/index.html) · [Per-visit measurements](../work/taftan-square/paired/results.json) · [Script builder](../tools/taftan_square.py) · [Palace staff](orchid-staff.md)

This private study adds 14 visible Steam messages in 12 scripts on Nigella. Record 48861 is a comment about a pause and adds no words. The builder reconstructs all 12 source scripts, including the native tests, using the local Steam Japanese text. Two line breaks in 48872 and the last break in 48886 occur only in the remaster. The English words, capitalization, spelling and punctuation follow Steam, including “Sinon're” and the lowercase “lair” in 48740. The latter names the place in the sentence where the original used the fixed lookup for place 3B.

## Where to look

The first eight controller visits start from Ellen’s earlier audience checkpoint at 221,272. Both cartridges reproduce the complete town entrance checkpoint at 224,080. The routes reach five different people outside and three inside two houses. Twenty-four other cases temporarily supply particular plot flags or character names. Those fixtures exercise the actual speakers and choices. They do not establish which heroes can reach each branch in ordinary play.

| Event | Steam | Setting | Return frame |
|---|---|---|---:|
| 460 | 48838 | The blue-clad resident below the guards | 224,450 |
| 45B | 48759 | Baron Godwin’s defeat | 224,410 |
| 45C | 48773, 48789 | The royal siblings on the western terrace | 225,095 |
| 45D | 48802 | Mikhail’s concern for the people | 224,644 |
| 45E | 48815 | Monika’s admirers near the south wall | 225,554 |
| 45C | 48773, 48789 | The resident in the eastern house on map 05B | 225,976 |
| 462 | 48872 | The climber in the southwest house on map 05D | 225,974 |
| 464 | 48895 | The climber’s companion across the table | 225,720 |
| 459, 45A | 48726, 48740 | Assisted appeal and call for help against Buné | 224,450 |
| 45F | 48831 | Assisted palace entry rumor | 224,450 |
| 461 | 48853, 48863 | Assisted mistaken identity, with and without the reply | 224,634 or 224,450 |
| 463 | 48886 | Assisted news of the lair after 45B’s flag check | 224,410 |

## Timing and names

Snes9x compares 35,149 samples and 95 images per cartridge. The controller schedules agree except for one additional three-frame A press on each 45C, 45E and 462 visit, where English has a second Steam page. Event, position, activity, clock, random state, funds and party agree throughout. The Japanese lookup temporarily uses a deeper WRAM interpreter frame. Each trial returns control on the same frame as its reference. These are the times for the recorded controls. The first steady text cursor can arrive earlier or later, for example 45D reaches it ten samples earlier and 464 eight samples later. The tests do not require every possible early press to work on the identical frame.

The climber still unlocks Mt. Taftan on frame 225,655. Sixteen native skip commands keep the original flag operation ahead of the additional pause. Dedicated memory captures show 7E:F475 changing from 10 to 90 on that frame on both images. No flag writes are added. In 05D the room animation outside the second page and after dismissal agrees with an independent Japanese recording one frame earlier. The same applies to the final fireplace on 05B. All other paired screens outside the windows agree at the same time.

The nine references to Mikhail or Monika choose the matching current hero’s typed name or the original character's Steam label. The actor, script address and original flags are distinct inputs. Two assisted audiences confirm that the 45C follow-up is suppressed when expected. Other fixtures deliberately vary the actor without the audience flag, including the extra remark about Mikhail. The typed and stock spellings of both characters give identical pictures. Eight capital Ws fit every applicable line. The longest wide-window line measures 194 pixels and the longest small-window line 131. The first draft split “without” in 459 and “person” in 461. The verified layout uses three short rows in each narrow field. Keep these wraps and the break after “put” in 48740 for the final editorial review.

## Safety and replay

The ordinary-only version is `9eaf5a19d418f3e03c616f2926c095f1adc9e537f7780e3d4ed5ee3239e0a7cb`. Its five visits match all corresponding pictures in the full trial. Only the precursor for 463 runs at a different address on the full version because it first enters 45B. The check pins both traces, including that single caller address change at 224,226 and residual stack data.

The full trial is `f0479ed0a7ccb25b2cc98797d7b15d39f8311bb1820ab6ba7a6c29d0aef24709`. The runs begin at 4F:BFC8, C278, C420, C5A8, C8A8, CB00 and D7E0. The C8A8 run ends before the guarded C9FA operand. The layout adds 437 Primula marks, for 1,499 total. The terminal fallback at 6B:0B1C tests the bank, cursor, limit and event at 6B:0F00 using the table at 6B:0F80. When those tests fail it restores the registers and continues to C0:1C8C. The earlier Sarah branch has first priority. Mesen checks 2,502 guard inputs with 45 hits, 4,713 earlier inputs, 276 Sarah cases, 74,184 bank probes and all 3,072 selectors.

```sh
python3 -B -m unittest tests.test_taftan_square
python3 -B - <<'PY'
from tools import taftan_square_run as run, taftan_square_check as proof
folder=run.ROOT/'repeat'
run.replay(folder)
print(proof.gallery(folder))
PY
```

The combined trial can reuse `run.record(folder, trial)` and `proof.joined(folder, trial, digest)`. The additional guard checks are `tools.taftan_square_probe.extra(folder, trial)` and `verify_extra(folder, trial)`. The standalone gallery and report do not publish or replace a release.
