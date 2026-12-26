# Three more visits to the throne

[Before and after](../work/mallow-throne/final/index.html) · [Measurements](../work/mallow-throne/final/results.json) · [Julian’s visit](salsify.md)

Mallow adds four Steam records in three scripts to Salsify. The emulator trial now covers 576 entries in 205 scripts. The two provisional Sorrel layouts remain in the trial. Keep Chervil and Juniper Events available for play.

| Script | Steam | What changed |
| --- | --- | --- |
| 909 | 53587 | Katarina uses Mikhail’s live name. The original movement command leads into the final wait. |
| 90A | 53601 | Monika’s prayer keeps all the English words. The extra SFC pause follows the first sentence. The last two lines scroll into view together. |
| 90B | 53624 and 53626 | Mikhail chooses between working and taking a break. The commands after the choices are unchanged. |

## Evidence and limits

All 13 pairs begin at Julian’s Salsify checkpoint at frame 136,300. The harness sets F484–F485 to select each branch. Julian’s graphic stays visible. The five edited names also set the leader slot to 5 and supply a typed name. These assisted tests leave the separate opening count unchanged. Natural access to these three scenes still needs recording.

* The default step starts at 136,351 in both versions. With the artificial leader substitution the original starts at 136,348–136,355 depending on the name. English starts at 136,351 throughout. Each visit returns control at 136,527. Eight W’s occupy the full eight tiles of the first line. Ignoring the empty trailing advance prevents an extra line break.
* The prayer was tested with 140, 183 and 250 frames between presses. The text waits begin 13 frames earlier, five earlier and one later. Each pair accepts all three presses and ends on the same frame.
* The choice waits from 136,371 through 136,522. Selecting work either directly or after down and up reaches the original Japanese government menu at 136,678. Rest and B both return control at 136,530.

The checks compare 6,729 frames, 22 dialogue captures and 13 outcomes per image. Two power-on routes covering 273,954 frames, eight speaker substitutions covering 4,216 frames and 19 pub pairs covering 32,232 frames match Salsify byte for byte in the captured logs, images and snapshots.

## Storage and replay

The three scripts occupy 53AA00–53AC30 including separators. The reader at 6AC300 uses the existing bitmap at 6AC000 for 53AA00–53B35F and passes variable text to 67A220. Only three of the 3,072 event slots and 83 of the 229,379 marker results change. The trial SHA-256 is `fcd725760c9dd86165592111c8675129e68c3b056feb30e805d883859783fd8c`.

Run `python3 -B -m tools.mallow_check` to verify the recordings and rebuild the gallery. Run `python3 -B -m unittest tests.test_mallow` to include negative tests. To record into a fresh directory, use the retained checkpoints and the following calls with the same output path.

```python
from tools import mallow_run as run
root = run.m.ROOT / "replay"
run.record(root)
run.earlier(root)
run.t.pub_record(root, control=run.m.parent())
```
