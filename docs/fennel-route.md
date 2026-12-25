# Loanne bedroom · controller evidence for 842

[Original Japanese gallery](../work/fennel-route/index.html)

Snes9x starts from power-on for both routes. Katarina uses the default spelling.
Monika’s controller enters Luna at character creation. All quoted ticks use
Katarina’s time base. Add 600 for Monika’s recorded frames. The input file uses
zero-based ticks, so the first emulator frame that receives a press at tick
6419 is frame 6420 on Katarina and 7020 on Monika.

## Where the routes split

Both routes enter 842 at tick 4103 on map 25F. Nine records play before the
branch at 6433, ending with Steam 58740. The Japanese program at FC:1038
executes `33 36 AA 08 43`. Monika transfers to 843 at 6434. Katarina takes
the fallthrough at FC:103D. Her path applies five flag writes with operands
`81 02`, `B8 07`, `BA 07`, `36 0F` and `37 0C`. Seven further speeches
play before `32 0B 48` transfers her to B48 at 7659 and B3A at 7660.
The controller records confirm both outcomes on Dill and Fennel.

| Steam | Native progression, in ticks |
|---|---|
| 58609 | The first call to Katarina ends in an automatic sequence. The image at 4270 shows the full report. |
| 58620, 58629, 58644 | The three native waits end at 4350, 4410 and 4470. |
| 58654, 58680 | The three requests end at 4500, 4590 and 4650, followed by the answer at 4680. |
| 58692, 58708 | Two pauses end at 5580 and 5640. The farewell ends at 5700. |
| 58740 | Both routes leave this wait at 6420. |
| 58767, 58798 | Katarina’s thought ends at 6630. The maid’s greeting has an automatic hold at 6918–6985. |
| 58809, 58818 | The instruction ends at 7230. Three responses end at 7290, 7320 and 7350. |
| 58834, 58851, 58857 | The last native explicit wait ends at 7410. The final two records lead into the window change and event transfer. |

The late Japanese response appears at 7659 and 7668. The next A press
starts at 7679 and the box is gone at 7684. In the English trial the response
is still visible at 7678. At 7700 and 8000 only the small fireplace flame differs
from the original, with 22 and 15 changed pixels respectively. The verifier
rejects any other changed pixels on those two frames.

## English checks

The isolated image `64f0fc91` and combined Fennel `e7474956` each have ten
replays. Two use controller input alone. The other eight replace the selected
player's spelling in RAM at tick 4103 with I, Li, the English canonical spelling,
or WWWWWWWW. The harness restores the previous bytes at the event transfer.
The display checks omit character creation for those
eight edits. The tests cover the native calls to Katarina, Monika, Mikhail,
the Baron title and Godwin, and verify the rendered substitutions from the
edited-name branch.

| Check per image | Katarina | Monika |
|---|---:|---:|
| Matched Steam records | 16 | 9 |
| Native explicit advances | 17 | 11 |
| English explicit advances | 21 | 15 |
| Frame captures checked for each spelling | 24 | 16 |
| Newly drawn rows checked for each spelling | 51 | 34 |
| All rows including retained text for each spelling | 87 | 69 |
| Later reference pictures on the controller run | 18 | 39 |

All 328 text markers are observed across the ten replays. The verifier compares
each entire white text layer with Bold, including punctuation, the other speaker’s
window and retained scrolling rows. It checks 75 word gaps against the
five-pixel spacing rule and verifies the raw bytes and return address for 90
native name calls.

The controller advances dialogue quickly to test the earliest practical handoff.
These inputs exercise regression cases. A player can take more time.
Both routes replace pulses in the interval from 5562 to 6424, with the upper
bound excluded. The four-tick A presses start at 5573, 5606, 5628, 5654,
5687 for Katarina or 5686 for Monika, then 6419. Katarina also replaces pulses
in the interval from 7360 to 7663 with presses at 7379, 7600 and 7647. The
original pulse at 7679 handles the last box. Fennel leaves all player-paced
waits available to a slower reader.

An earlier Monika test at 5687 reached 843 on schedule but changed a camera
step at 9653 in event 849. The random cursor then differed at 15835, and the
party differed at 27250. Replaying from reset with the one-tick adjustment
preserves all sampled random positions, clock, funds and party data. A negative
test retains the original divergence. This verifies the two tested schedules,
without claiming identical randomness for arbitrary reading times.

Katarina reaches 496 by 18070 and Monika reaches B3E by 36400 (37000
actual). All 57 later campaign screenshots match. Inside 842, shifted scripted
movement changes the sampled position on 102 frames for Katarina and 92 for
Monika, with the same sequence of positions. After the handoff, the two long
routes agree on position, event, cursor, activity and the compared gameplay
fields. Stale name buffers and the full WRAM digest can differ.

## Running the checks

Run `python3 -B -m unittest tests.test_fennel_route` with private recordings
available. `tools.fennel_route.capture` takes a destination root, an image and
either `katarina` or `monika`. Use the optional `points` for normalized
screenshot times and `presses` for triples of start, exclusive stop and button.
Button 8 means A, and 255 means release. Later entries override earlier
entries. The stop frame is always captured. `inspect` reports observed holds
and calls. `compare` reports the first changed ticks by field and a second
comparison aligned on the actual event transfer.

The Monika reference uses the keyboard tape and four 15-frame release windows
from the earlier forest verification. The original recording logged those
button samples before the release was applied. A separate Katarina reference
continues through the Loanne gate to 18940 using the longer farewell schedule.

The following builds fresh evidence in empty private folders. Skip the recording
calls when rechecking existing data.

```python
from tools import fennel as f, fennel_route as route
base = f.d.read()
route.record(route.CONTROL, base, long=False)
route.record(route.LONG, base)
route.capture(route.ROOT/'tail', base, 'katarina',
              points=(7659, 7668, 7684, 7700), stop=7750)
route.gate(route.ROOT/'gate', base)
route.verify()
route.gallery()

root = f.FINAL/'bedroom'
trial = f.read()
route.record_trial(root, trial)
route.verify_trial(root, trial, f.palace.event(base), f.palace.PAGES)
```
