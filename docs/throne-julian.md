# Julian’s answer in Loanne

[Paired pictures](../work/throne-julian/evidence/index.html) · [Julian timing comparison](../work/throne-julian/tempo/index.html) · [Earlier timing comparison](../work/throne-pace/index.html) · [Guarded Sycamore results](../work/throne-julian/BB/results.json)

B59 uses one sequence at FC:CB84 for Steam 71632, 71640 and 71644. The Japanese words, live slot 00, lower window, portrait and wait commands identify that exact passage. The trial keeps the original nine-by-three windows, reflows the English and preserves the scroll before the final line.

| Speaker | Steam text |
|---|---|
| Monika | Sir Julian, thank you for your strength. |
| Julian | Seemed like the thing to do, and my pops always said... |
| Julian | Well, you get the idea. |

The script retains the live name. Five pixels separate the final **r** of Sir and the first letter. The upper window stays visible while Julian’s last line scrolls into the lower one. Every white pixel of the two windows agrees with the Bold rasterizer before and after that scroll. The next exchange starts with Ellen at Steam 71655.

## Timing and replay coverage

The earlier timing review compares identical Khalid and Thomas layouts. The original two holds last 116 and 132 frames. The longer option uses 180 and 164. Separate checkpoint runs tapped or held A, B, X, Y and Start under both choices. None of these 20 runs advanced either timed exchange early. The [measurements](../work/throne-pace/measurements.json) and silent comparison use real Snes9x frames.

For Julian, the two-letter labels give the preceding exchanges’ timing first and Julian’s timing second. A denotes the native holds. B gives more reading time. Only the Julian timer arguments change between AA and AB, or between BA and BB. AA and BA use the same earlier timer bytes as their respective parents.

| Case | Julian’s two holds in frames | First hold begins | Second hold begins | Next manual pause begins |
|---|---|---:|---:|---:|
| AA | 68, 52 | 73,134 | 73,212 | 73,813 |
| BA | 68, 52 | 73,230 | 73,308 | 73,909 |
| BB | 112, 76 | 73,230 | 73,352 | 73,977 |

AA and BA each have a parent and trial replay from power-on, using the same controller schedule. Julian’s name lookup starts one frame later in English and the waits start two frames earlier. The next manual pause absorbs this difference before the recorded tap at 74,000. Both pairs agree on the surrounding screenshots, all 6,684 boss callbacks and the map, event, position, activity, party and random cursor across 23,451 field samples. The checks normalize the changed B59 cursor and limit. They do not assert identical full WRAM in the translated scene.

BB was also played from power-on on the guarded Sycamore build. The longer holds add 68 frames compared with BA and leave 23 frames before the same tap. The battle trace, outcome, original name calls and Thomas’s earlier skip remain intact. The standalone timing comparison uses the BA checkpoint. The separate AB combination has build and guard tests only.

Five assisted cases for each of AA, BA and guarded BB restore a checkpoint at the start of B59 and set the player slot and name directly to test Julian as I, W, Jo, Luna and eight W’s. The tests verify the preceding nine pictures and both new ones, then stop during the second hold. They cover edited-name rendering, not natural travel as Julian. Legacy edited kana and hardware remain untested.

## Integration

The standalone code accepts the frozen earlier build `c810f877453b3b3cb7614b28fab3f72cc6c42f7ff8dc1fda4b3d4bc40f03368b` or its timer-only variant `ff4a87dee7e182278b7151e07e71654deb6bbd7ec30ba25ee3945282547f00a2`. The Julian portion begins at 55:54E1, rejoins the original script at 55:55A6 and moves the exclusive end to 55:59FA. Only B59 changes in the directory. The bitmap adds 39 entries, bringing bank 55 to 167. All 3,072 directory lookups and 229,379 marker samples pass on both standalone builds and guarded BB.

Use `combined` for Sycamore. Its keyboard clear routine occupies 55:6A40, the earlier standalone mask address. The combined overlay redirects the new name record to 55:6C00–6CFF and checks the destination against the original mirror. Tests compare the guarded keyboard and punctuation code before and after all four combined variants. The combined BB digest is `5cc92e4d02c1cca8406da120ea81bfe2ad9a26a50119a8ca9ac3a214c4fcc694`.

```sh
python3 -B -m unittest discover -s tests -p 'test_throne*.py'
python3 -B - <<'PY'
from tools import throne_julian as j, sycamore
base = j.SOURCE.read_bytes()
print(j.verify(j.ROOT / "evidence", base)["B"]["controller"])
parent = sycamore.guarded()
trial = j.combined(parent, earlier="B", julian="B")
assert j.r.sha(trial) == j.COMBINED["BB"]
print(j.verify_combined(j.ROOT / "BB", parent)["routing"])
PY
```

To refresh the standalone pairs, call `j.record(root / "A", "A", base)`, then `j.record(root / "B", "B", j.p.build(base))` and `j.write(root, base)` in a fresh directory. For another BB recording use `j.capture` with mode B, `julian="B"` and the pinned candidate digest. Run `j.t.probes` on that image before verifying.
