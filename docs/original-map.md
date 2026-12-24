# A16 on the rooftop

[Compare the two routes](../work/original-map-review.html) · [Mesen fixture](../tests/mesen/original-map.lua) · [Verifier](../tools/original_map.py)

Steam line 31616, “Yaaargh!”, appears in full on the original rooftop map. As the speaker falls, the window moves down and left until the beginning of the line passes offscreen. The Japanese game does this too. The earlier room test placed the first row above the camera for the whole line.

## Reproduce

Run from the project root with the local source files, database, Mesen and the [combined trial](multibank.md) prerequisites available.

```sh
python3 -m unittest discover -s tests -p test_original_map.py
python3 -m tools.original_map
```

The second command runs four isolated Mesen sessions and prints the evidence folder under `work/`. Each session uses a temporary cartridge and disposable SRAM. The command writes `results.json` in that folder and refreshes the local gallery. It leaves `build/latest-build` alone.

## Route evidence

The Rev 1 pointer table at `F8:0500` locates map `1BF` at `F8:8FA0` and the rooftop, map `1C7`, at `F8:8DC6`. The source map lists `0A14` and `0A12` at `F8:8FD3`. Its first local jump at `F8:8FE0` is `81 C7 01 20 24`. Event `A14` fades out and takes local jump zero. Mesen confirms that the game then loads map `1C7` at (32, 36).

The fixture selects A14 during Katarina’s room interaction and supplies the source map’s local jump pointer in work RAM. The game loads the destination, places the actors, and controls the camera and dialogue window. The usual linked replay supplies the post-combat continuation flag at `FC:C807`. Reaching the source map through normal play and winning the battle remain separate tests.

| Flag 39 | Scene | Call to A16 | Return |
| --- | --- | --- | --- |
| 0 | Boy present, A14 | FC:8B9B | FC:8B9D |
| 7 | Boy absent, A14 branches to A15 | FC:8C04 | FC:8C06 |

Flag value A also branches to A15 in the script. The replay exercises value 7 for that path.

## Checks and limits

In all four runs, drawing starts on frame 10490, the timed wait starts on 10495 and the close command runs on 10546. The script returns to the expected caller on 10683. Frame 10507 shows the entire text, with 236 white pixels in Bold and 74 in Japanese. The verifier checks all 108 English tile patterns against the font and reconstructs each language’s lettering from video memory.

The first few screen captures can still show a partial draw. The verifier requires the full line by frame 10500 and checks all 47 frames through the close command against the visible portion of the lettering. It also counts any immediately preceding full frames. The actor can move a few pixels earlier or later across repeated runs, including repeats of the same cartridge. The test allows that variation and records the position on each matching frame.

Across two four-session comparisons on the indexed trial `52fc92ea…a506d707`, the full line was visible for 35–37 frames in English and 36–38 in Japanese. The gallery reports the first clipped frame from the latest run. Reading comfort during the fall still warrants playtesting.
