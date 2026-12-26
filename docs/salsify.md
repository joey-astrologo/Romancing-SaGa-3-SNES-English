# Julian tries the throne

[Before and after](../work/salsify-throne/paired/index.html) · [Four replies](../work/salsify-throne/paired/index.html#voices) · [Measurements](../work/salsify-throne/paired/results.json) · [Cress](cress.md)

The English trial adds Steam records 53547 and 53553 to script 908, bringing the total to 572 entries in 202 scripts. Japanese has one reply at this point. Steam chooses between four replies for eight speakers. The translated script reads the game’s existing speaker setting and preserves the native branches, both button waits and all movement commands.

## Controller visits

Both Snes9x routes use fresh SRAM, accept the Princess Guard offer and follow Julian into the throne room. The approach to the seat is identical on Cress and Salsify. Each pair agrees on input, map, position, event activity, clock, random cursor, party and final image. The 273,954 frames per build include the following milestones.

| Action | Immediate acceptance | Acceptance after Monika asks |
| --- | ---: | ---: |
| Reach event 908 | 136,325 | 136,625 |
| First A press | 136,431 | 136,731 |
| Seated hold | 136,438–136,455 | 136,738–136,755 |
| Second A press | 136,644 | 136,944 |
| End of event | 136,652 | 136,952 |
| Return to original position | 136,661 | 136,961 |

The checks follow the eight one-pixel steps toward the seat and back. The first English line is ready one frame later. Julian’s second line is ready two frames later. Both versions accept the same scheduled buttons. The player can choose the reading time.

## Additional checks

Eight pairs begin at frame 136,300 and set only the speaker byte at F4BE. The graphics still show Julian. Julian, Thomas and Mikhail share one reply. Sarah, Monika and Katarina share another. Ellen and Khalid each have their own. The second pause begins from two frames earlier to two frames later across the eight voices. These checks exercise the text selection independently of the story conditions for reaching the throne.

Three assisted flag changes redirect the native script to 909, 90A or 90B. All three paths reach their original first screens, including the work menu on the 90B branch. These checks end at that screen. They do not exercise the menu outcomes or translate those branches. All eleven checkpoint pairs total 4,606 frames per build.

## Storage

The prior range for ordinary text blocks at 539C00 ended before 53A7B0. The trial copies its 374 bitmap bytes from 5D1100 to 6AC000 and extends the lookup to just before 53B360. The old table remains intact. Script 908 occupies 53A8E8–53A9DC including its separator. The adjacent lookup beginning at 53B360 is unchanged. The checks compare all 3,072 event slots and 229,379 marker results. Only the 908 slot and 36 new marks differ.

Nineteen pairs replay earlier Loanne conversations through 481, 48C and 491. The logs, snapshots and 97 screenshots per build match over 32,232 frames. The private image has SHA-256 `a0d7cf183da7a938871ebc8ed76d202a9eff2895d1b3418c60e61c26a8191bb5`. It inherits the provisional Sorrel layouts.

Run `python3 -B -m tools.salsify_check` to verify the local recordings and rebuild the report. Run `python3 -B -m unittest tests.test_salsify` for negative tests. To capture again in an empty output directory with the retained throne and pub checkpoints, run the following calls.

```python
from tools import salsify_run as run
run.record()
base = run.p.parent()
run.captures(run.ROOT / "branches", base, run.p.build(base))
run.pub_record()
```
