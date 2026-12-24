# Four dialogue lines on their original maps

[Compare all 14 windows](../work/map-windows-review.html) · [Replay tool](../tools/map_windows.py) · [Map fixture](../tests/mesen/map-windows.lua)

All four lines that crossed the edge of the earlier room fixture fit on their own maps. Six Mesen sessions compared the Japanese Rev 1 cartridge and the indexed [combined trial](multibank.md) `52fc92ea…a506d707`. The two versions put each line at the same position and closed its window on the same frame with the recorded inputs.

| Scene | Event | Steam line | Text origin in pixels | Japanese pause | English pause | Close |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Muse’s house | 554 | 66873 | (80, 111) | 15124 | 15126 | 15282 |
| Faros house | 722 | 63460 | (32, 63) | 8640 | 8644 | 8802 |
| War council | 859 | 61751 | (16, 79) | 11700 | 11701 | 11862 |
| War council | 85A | 61876 | (48, 31) | 9902 | 9906 | 10062 |

The checks include ten more translated windows from these scenes. Lines 66266, 66272 and 66879 previously lost part of an empty margin in the [room test](after-call-routes.md). Their entire text rectangles now fit. No script, window, font or timing changes were needed.

## Run the checks

Use the same inputs and tools as the combined trial, including the local database, Mesen and Pillow.

```sh
python3 -m unittest discover -s tests -p test_map_windows.py
python3 -m tools.map_windows
```

The replay command creates temporary cartridge copies in isolated sessions and prints the capture directory under `work/`. It records the trial hash and window measurements in `results.json` and refreshes the gallery. It leaves the playable build unchanged.

Each pair checks the active map at the pause, script addresses, drawing steps, slot, dimensions, pause and close. The test reads white pixels from every tile in the captured text layer and compares them to every white pixel inside the same rectangle on the 256 × 224 screenshot. It independently compares the English tile patterns and used tile numbers with the Bold font. Each screenshot is taken 12 frames after the corresponding pause begins. The longer English lines reach that pause up to six frames later.

## How the replays enter each map

The [fixture](../tests/mesen/map-windows.lua) starts at Katarina’s room interaction 406. It supplies the original local jump table pointer in work RAM for the first map load. The original game loads the destination and places its actors. The verifier checks the map pointer table at `F8:0500`, the entrance records, the interpreter’s jump address and the resulting map and player coordinates.

| Destination | Entrance record | Tiles | Setup |
| --- | --- | --- | --- |
| 301 | F8:0D94 | (21, 32) | Map 003 lists 54E. It takes jump 3 and later transfers to 554. Flag 33 is C for the Thomas branch. |
| 21C | F8:1E1E | (23, 32) | Town map 217 has the entrance to the house. Its interior lists event 722. The fixture runs 722’s own local jump zero once with the entrance record, then restores the script cursor to the start of 722. Flags 36 and 80 are C and A. |
| 24E | F8:BA1C | (31, 21) | Event 859 uses jump 1 from map 24F. The fixture sets flag 80 to 4 and flag 34 to C as on the branch from 858. The normal call to 85A returns to 859 on frame 10602. |

These are targeted map replays. They skip travel, use controlled story flags, and can show a different party or player sprite from ordinary play. The Faros case starts the conversation at the entrance without walking to the door. This checks the dialogue with the house’s actual actors and the camera at that entrance. A continuous playthrough remains useful for confirming the trigger and approach. The [rooftop fall](original-map.md) has a separate test for its moving window.
