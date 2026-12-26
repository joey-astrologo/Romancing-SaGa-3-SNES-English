# Thomas's Goblin encounters and the Archfiend Palace

[Open the controller comparisons](../work/brunnera/balanced/index.html) · [Measured results](../work/brunnera/balanced/results.json)

The five English labels appear 35 times in 31 pairs of screenshots. The first five turns each cover five party positions. Expand those turns in the gallery to inspect every red target. The last three encounters show Thomas and Charl on their way to rescue Gon. All images come from the original controller schedule. The assisted tests below are separate.

## Wording and placement

The builder checks the original Japanese record and bytes against the local Japanese and English Steam rows. White ink determines the clear margins, excluding the one-pixel outline. These are action titles, attacker labels and target names. There is no speech punctuation.

| Source | Steam table and row | Japanese | English | Appearances | Left / right pixels |
| --- | --- | --- | --- | ---: | ---: |
| FD:0C80 | enemies 64 | ゴブリン | Goblin | 27 | 3 / 32 |
| FD:0E00 | enemies 112 | かまいたち | Kamaitachi | 2 | 15 / 15 |
| FD:3864 | enemy_skills 170 | ウインドダート | Wind Dart | 2 | 27 / 28 |
| FD:1180 | enemies 224 | 鬼火 | Firespit | 2 | 2 / 2 |
| FD:38BE | enemy_skills 179 | セルフバーニング | Self-immolation | 2 | 21 / 22 |

For final polish, Goblin follows the left edge of the other red target names. Both blue panels keep their original size and position. The 40-pixel Firespit lettering fits in the 44-pixel interior of the lower attacker panel. Its last tile preserves four pixels of the right edge. This is a separate graphic from the red target. Wind Dart reuses the earlier English strip for owners 15A6 and 15B5. Its new formation uses owner 1597. No label was shortened.

## What was exercised

Snes9x ran twice from power-on for 169,771 controller samples. Event, command cursor, map, party, random cursor and clock agree throughout. Only the whole work RAM checksum changes on 1,436 samples. The early selections account for 600 of these. The final difference is at 163,082. All nine cold CPU samples agree. Three clips use each side's own checkpoints and must reproduce the corresponding cold trace sections exactly.

| Clip | Detailed frames | Visible differences | CPU samples | Mid-draw differences |
| --- | ---: | ---: | ---: | ---: |
| First two turns | 2,399 | 240 | 90 | 0 |
| Next three turns | 7,799 | 360 | 135 | 0 |
| Inside the palace | 11,290 | 244 | 99 | 12 |

The checker bounds the changed drawing, stack and tile bytes. It checks every detailed frame, including the actor, name position, outline, ink and all pixels outside the changed windows. The upper and lower panels appear on different frames. Underlying art can reappear through the translucent stipple when a kana disappears. The checker requires identical background elsewhere. The 12 CPU differences occur inside active transfers on the palace turns. Their following samples match.

The accepted red requests require four cells, the native eight-byte name, events B3E, B44 or 57D and one of the five verified party positions. The two earlier maps use all five on the controller route. Only the first two positions were seen on 57D. The other three combinations there were verified by assistance. The two new blue pairs are confined to the observed owners, coordinates and maps. The lower Firespit reader advances two bytes to skip the first Japanese glyph. Self-immolation omits the leftmost outline pixel of セ in the preceding tile at 843C. Both pre-call captures have FC there, the original drawing changes it to FD, and the trial preserves FC.

Mesen checked 104 requests in pairs. The 21 accepted combinations keep the original frame, scanline, registers and stack pointer. Their clock differences range from −22 through +18 master clocks. All 57 earlier or unrelated calls finish at their original clock. The 26 rejected cases preserve their native graphics, including a third Spiderweb owner that also finishes at the original clock. Six rejected cases using the selected sources move one scanline, up to 652 clocks. Other formations using those exact sources still need a controller replay when reached.

## Guarding the timing

The earlier isolated trial restricted Goblin to the last battle. That added time to earlier rejected Goblin selections. The [old run](../work/brunnera/fix1/field.tsv) first differs in work RAM at 38,976, changes battle state at 40,479 and diverges in the random cursor at 40,500. The regression test requires the verifier to reject it. The corrected trial covers all 27 observed requests with a common balanced five-position reader.

The overlay uses 32 disjoint edits totaling 2,241 bytes before recomputing the checksum. The graphics and extensions occupy verified mirror bytes within 6E:1100–1EDF. ED:6201–625E contains two FastROM dispatches. The lower reader diverts the original Archanoid and Goblin rejection paths directly to their secondary checks, freeing two redundant comparisons for the new names. In the upper path the sole jump to 5E:D300 moves to ED:6220. Existing Spiderweb matches trim 22 clocks from their delay. A rejection takes the new continuation from 5E:D351 through D358 and rejoins FE:AADC with X still holding the native source. The caller, transfers, padding, direct references, mirrors, directory entries and original records are checked before installation.

## Repeat the checks

Run `PYTHONPATH=. python3 -B -m unittest tests.test_brunnera`. For the existing standalone recordings use the following calls.

```python
from tools import brunnera_check as q
base = q.b.parent.read()
trial = q.b.apply(base)
result = q.verify(q.u.ROOT, base, trial)
```

The Carnation parent is `4acd8f5fea01e961a39a1065e75448098dfcc53181772efd6a14f16f6bc0164a`. The isolated trial is `92985010da8020e060974c9905c3d4b2eecfeec08ad3c42296087e975cfb861c`. For paired integration, pass the cartridge without this overlay as `base`. Choose a fresh local directory, then call `q.u.record(root, base, trial, tape, shots)` followed by `q.publish(root, base, trial, tape, shots, pins=q.digests(root))`. Check the results and store the approved digest tuple for future `q.verify` calls. These checks expect the existing battle schedule. They do not stage a build.
