# Hiding the dungeon key

[Before and after](../work/lilac-key/final/index.html) · [The escape](../work/lilac-key/final/index.html#escape) · [Earlier route](../work/lilac-key/final/index.html#timing) · [Measurements](../work/lilac-key/final/results.json)

Lilac adds four Steam records across four scripts to Iris. This brings the private emulator trial to 593 records across 218 scripts. The two Sorrel layouts still need review before staging.

## How to reach the cells

During Katarina’s first visit to the palace, leave her bedroom and take the northeast staircase to 255. Head to the southwest corner of that floor. Approach the stairs from the right along the row at Y 568. Walk left past the guard. Downstairs on 257 the key is on the table. Press A facing the key from above. Follow the passage around the central wall and walk into each cell door from below. The rightmost cell is empty. Inspect it again after hiding the key to see 411.

| Event | Steam | Original address | English address | Purpose |
|---|---:|---|---|---|
| 40E | 62777 | FB0C4B | 53B120 | Take the key |
| 40F | 62796 | FB0C74 | 53B195 | Check an occupied cell |
| 410 | 62810 | FB0C86 | 53B1DB | Hide the key in the empty cell |
| 411 | 62830 | FB0CCC | 53B2AC | Return to the hiding place |

The first sentence keeps the original pause after the mention of the dungeon. The empty cell uses a clean window for the second thought. The original flag and sound commands are preserved. Seven native skips align the two writes and the first empty-cell pause. On the standard walk the key byte at F4BD changes from 00 to 08 at 10,721, then to 09 at 12,063. The first key pause is ready five frames later in English. The occupied cells and the return visit finish drawing seven frames later. The scheduled button presses still advance the text and return control on the same frames.

## What the recordings prove

Four paired Snes9x walks from power-on cover 72,964 frames per build. No save-state loads, flag edits or player substitutions are used on these walks. The verifier checks each input, map, position, active event, call depth and party digest. It compares the equipment, inventory, storage and key values at the sampled transitions.

* Leaving the key on the table gives the usual locked-door reply and leads to the guard’s rescue in 412. Carrying it also leads to 412. Both versions reach B59.
* Hiding the key before returning to the bedroom reaches 412 at 17,046 and 413 one frame later. Walk left to face the door, then down to escape. The stairs return Katarina to 04C. Hiding equipment in the right bedroom cabinet before collecting the key adds 563 frames and leaves the cabinet flag at 20 in hexadecimal. Both versions retain the stored equipment through the escape.
* Fourteen paired replays from the dungeon checkpoint cover a further 26,775 frames per cartridge. Each moves one of seven A presses either 40 frames earlier or 65 later. The verifier compares all white pixels against Bold on 114 English captures across both sets. Additional checkpoint recordings cover the rescue greeting and the next conversation, 414, which remains Japanese.
* The new addresses occupy 53B120–53B315 with separators. The final occupied code byte is 53B314. The 3,072 selector lookups and 229,379 marker samples differ only at the four slots and 87 new tile starts. The original Japanese bank remains intact.

## The established Pidona walk

The same door checks 410 on the way out of the cell even if Katarina never took the key. With the original input, Lilac reaches the first Myules encounter at 20,020 instead of 19,651. The remaining inputs miss the ferry. That run remains in `final/ordinary`.

The controller fixture in `tools/fennel_input.py` checks the exact 410 slot before moving the four-frame A press from 12,293 to 12,288. Both builds show identical completed speech at 12,288. The adjusted recording in `final/pidona` matches the earlier position, event, activity and party on all 34,700 frames. The script cursor and call depth differ temporarily after the earlier press. Full memory digests agree from 14,069 to the Pidona inn. No game code controlling randomization or movement was changed.

## Reproduction

The trial SHA-256 is `56e5a912e5b8e779b100e3e9300becf77d0edd7c082af1b4055805f535791e1e`. Run `python3 -B -m tools.lilac_check` to verify and rebuild the report. Run `python3 -B -m unittest tests.test_lilac` for the regression checks. To record in a fresh directory with Iris’s retained control, use the following.

```python
from tools import lilac_run as run
root = run.q.ROOT / "replay"
run.record(root)
run.extra(root)
run.pidona(root)
run.meeting(root)
run.rescue(root)
```
