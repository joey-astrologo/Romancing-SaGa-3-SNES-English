# English arrival in Sinon

[Compare the screens](../work/arrival.html) · [Play the build](playtest.md) · [Original tavern map](tavern.md)

This page describes the earlier arrival build used as a regression reference. The [playable build](exchange.md) also includes the following two speeches.

The [compiler](../tools/arrival.py) uses the English wording from Steam lines 59681 and 59695. It keeps the original SFC pauses, including the short wait before line 59701. The greeting fits in one row. Julian’s weather report breaks after the first sentence and after the word “goblins”.

| Window | Text width including outline | Available per row | Draws |
|---|---|---|---|
| Innkeeper | 124 px | 144 px | 8 plus one blank |
| Julian | 201, 198, 131 px | 224 px | 13, 13, 9 plus one final blank |

Each speech ends with one transparent draw. Including the two newlines in Julian’s speech, this gives the original 9 and 38 dispatches. The wait remains `2B 08`. The tests compare the opening positions, the time of each draw, both button pauses and all subsequent dispatch frames. The name branch and everything after it still use the original Japanese bytes.

## Placement

The fourth directory entry redirects `84A` to `FC:E400–E6D1` inclusive. The 722-byte copy occupies part of the former font region freed by [relocating the masks](storage.md). The original 567 bytes remain in place. The Latin renderer checks the bank, event number and cursor range. The two English runs start at `FC:E418` and `FC:E45D`. The original wait at `FC:E508` ends Latin rendering for this event.

This reference uses 40 Bold glyphs. D and M follow the original 38 in the reserved mask area. The 409-byte renderer ends seven bytes before the event directory. The reference image is 4 MiB with checksum `DE22`.

## Repeat the checks

Use the [local prerequisites](regression.md#run-locally). Each reference directory is the path printed by the preceding replay command. Previously verified reference runs can be reused.

```sh
python3 -m tools.build
python3 -m unittest discover -s tests -v
python3 -m tools.regression --bold --saves --jobs 8
python3 -m tools.ride_check "<passing Bold directory>" --jobs 8
python3 -m tools.arrival_check "<passing ride directory>" --jobs 8
```

The [suite](../tools/arrival_check.py) verifies the three-event reference hash, compares 41 cases with that run and replays the six tavern routes again on the previous cartridge for a frame-by-frame comparison. Mesen checks 74 tavern captures per build. Each translated route also checks 162 font mask reads and the corresponding width reads. The BG3 checks cover the full text areas including the unused fourth row of Julian’s window. Thomas and Ellen keep their eight-character test names. Sarah and Thomas branch to `84B` while the other four continue to `84C`.

The six additional runs use bsnes, bsnes2014 Accuracy and Snes9x before and after the change. Gameplay frames 5300, 5442 and 5550 show the greeting, weather report and the next request. The tests compare foreground letters and outlines against Mesen and check the blinking arrow separately. Animation behind the translucent boxes can vary. The following request must match the previous build’s entire frame on each core. Accuracy and Snes9x also expose the event and script cursor.

The save suite covers nine writes and 27 fresh loads involving Japanese Rev 1 and both Bold builds after Katarina’s choice. Mesen checks all 3,072 event lookups on the pilot and an additional 3,072 on a synthetic directory. Physical SNES and FXPak Pro checks remain open.
