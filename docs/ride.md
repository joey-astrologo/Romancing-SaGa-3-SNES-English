# Monika’s ride in the rain

[Compare the two captures](../work/monika-ride.html) or [play the pilot](playtest.md). On Julian’s route the clouds follow the last English page outside the inn. Wait for the horse to stop. Monika’s line appears automatically. The current build continues with [two English speeches in the tavern](arrival.md).

## Text and timing

The 197-byte Japanese event `849` starts at file offset `3C1867`. Its sole speech at `3C186F–3C1886` matches remaster line 59594. The [compiler](../tools/ride.py) checks the original event digest and exact database span. It uses the full English wording, preserving the three displayed lines. The remaster ends the line with a pause. The SFC game uses an automatic wait and close.

| Row | Width including outline | Space left | Draws |
|---|---:|---:|---:|
| 1 | 58 px | 86 px | 4 plus one blank |
| 2 | 139 px | 5 px | 9 |
| 3 | 114 px | 30 px | 8 |

The first row ends with a newline. Filling all nine blocks of row two advances the game to row three automatically. The last two glyph slots added to Bold are Y and v. All 36 earlier indices remain unchanged.

The Japanese line takes 21 dispatches. The English version uses 22 draws and one newline. One draw is empty to make the difference exactly two frames, the smallest increment available on the SFC wait command. Changing `2B 40` to `2B 3F` keeps the close at frame 156 relative to the start of the event. All bytes from the close to the end remain identical, including the dismount, rain and branch to Mikhail’s route.

## Placement

The three-event reference uses the [integrated layout](integrated.md). The 390-byte renderer at `FA:5C80` accepts Latin blocks for `401` and `849` in FA and the existing speech ranges of `846` in FC. The 21-byte directory at `FA:5E20` has room for 13 total entries before the new script. The 274-byte translated event occupies `FA:5E80–5F91`. The first 38 of 128 reserved masks at `ED:D000` are populated. The 4 MiB image changes 4,386 bytes and has checksum `056F`. All original event ranges remain intact.

## Reproduce

Use the [local prerequisites](regression.md#run-locally). The final command takes the directory printed on the first line of the previous run.

```sh
python3 -m tools.build
python3 -m tools.regression --bold --saves --jobs 8
python3 -m tools.ride_check "<passing Bold directory>" --jobs 8
```

The [ride suite](../tools/ride_check.py) assembles the three-event reference cartridge. It checks all 3,072 event IDs in Mesen and repeats the sweep with 593 synthetic entries. The 41 paired replays cover the 39 original Bold cases plus Japanese Julian and Monika’s route. Six paths display the English line, including Thomas and Ellen with custom names. Mesen checks the tile data, 78 glyph reads per appearance, the timed close and the event transfer. Mikhail continues to event `845`. Julian, Thomas, Sarah, Ellen and Monika continue to `84A`. Khalid bypasses `849`.

Three additional pairs run Julian through the ride on bsnes, bsnes2014 Accuracy and Snes9x. Each full dialogue frame matches the corresponding Mesen image after color normalization. Each emulator’s frame at the start of the tavern matches its own earlier build. The save matrix includes nine writes across the Japanese game and both Bold versions plus 27 fresh loads involving the three-event version. Save coverage still concerns slot one after Katarina chooses Continue preparations. Hardware and full playthroughs remain open.
