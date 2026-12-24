# Julian’s news and Ellen’s reply

This page records the earlier ship reference. The [current build](tavern-end.md) also translates the following five pages and moves the name masks.

[View eight screenshots](../work/ship.html) · [Play the pilot](playtest.md) · [Full event map](tavern.md)

Julian, Ellen, Khalid and Monika stay in the tavern for this exchange. Sarah and Thomas take the kitchen exit before it starts. The [compiler](../tools/ship.py) uses the full Steam wording from lines 59844 and 59864. Bold gains the capital O for “Okay...” without changing the previous 42 glyphs.

| Window | Row | Default width including outline |
|---|---|---|
| Julian | Ellen, | 29 of 224 px |
| | I heard a ship from Yarmouth | 156 of 224 px |
| | docked in Myules. | 93 of 224 px |
| Ellen | Okay... | 36 of 144 px |
| | So what? | 49 of 144 px |

## Names and places

The stock interpreter still runs `4A 01`, `3B 19` and `3B 09`. Each expands into the same temporary buffer at `7E:D56D`. The [renderer](../asm/room.asm) checks the event, saved return address, length and bytes before using the English masks. Each return identifies the specific substitution in this dialogue.

| Return | Expected contents | English rendering |
|---|---|---|
| `FC:E6AC` | `85 AB AE` | Ellen with the comma. An edited name uses its original glyphs and a separate comma. |
| `FC:E6CF` | `A5 E5 A0 8E` | Last four blocks of the Yarmouth line |
| `FC:E6E0` | `A1 B5 AA 8E` | Last four blocks of the Myules line |

English word order moves the two place calls six and four frames later respectively. Each port takes four native draws. The compiler composes the entire row before splitting off the last 64 pixels, so a letter crossing that boundary keeps its spacing. Julian’s pause, both of Ellen’s pauses and the exit frames stay unchanged. The subsequent Japanese place lookup uses the original renderer.

The 956-byte copy of `84A` occupies `FC:E400–E7BB`. The eleven new blocks occupy `FC:E8C0–EB7F`, immediately before the previous name masks. The 746-byte renderer at `FA:5B10` leaves 38 bytes before the directory. Check space before extending it again. The 4 MiB image has checksum `3FF7`. The [playtest guide](playtest.md) lists the current build’s hashes.

## Repeat the checks

Use a passing [kitchen run](kitchen.md#placement-and-checks) with its individual replay directories.

```sh
python3 -m unittest discover -s tests -v
python3 -m tools.ship_check "<passing kitchen directory>" --jobs 8
```

The [suite](../tools/ship_check.py) compares 44 paired cases. Mesen checks the complete tile patterns for both windows, including the unused fourth row. Julian’s text and tile map must remain byte-identical during both replies. Five [reviewed frames](../tests/mesen/ship.json) cover the new text and the next two pages where some English remains visible. The subsequent screens return to the original Japanese references. The two kitchen routes must never read the new masks.

The six extra libretro sessions check Julian before and after the change on bsnes, bsnes2014 Accuracy and Snes9x. Frames 5980, 6018 and 6072 show the news and replies. Frame 6155 shows the scroll into Japanese. Accuracy and Snes9x also check the event bounds, script cursor and buffered names. The save suite covers nine writes and 27 fresh loads after Katarina’s choice. Two CPU sweeps check all 3,072 event IDs on the playable and synthetic directories. Hardware testing remains open.
