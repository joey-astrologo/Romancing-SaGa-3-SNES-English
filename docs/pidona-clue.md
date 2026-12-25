# The trail to a free night in Pidona

[English inn and clues](../work/pidona-clue/rooms/index.html) · [Independent clue trial](../work/pidona-clue/paired/index.html) · [Measurements](../work/pidona-clue/rooms/results.json)

The extra choice comes from a conversation chain. **Buying the jewel alone leaves the ordinary room offer in place.** The servant must give a lead, the man in pink must ask for the jewel, and the shopkeeper must see it after the player closes the shop. The inn checks Thomas’s story flag and the resulting Pidona progress.

## Controller route

Starting from [the two palace guards](pidona-street.md), follow the central stairs south. Enter the house on the left near the bottom. After the welcome, approach the servant from below on map 2E8. Leave through the south door, take the next flight of stairs and enter the pub to the right of the inn. Walk around the right side of the table and speak to the man in pink from his right. The shop is west of the inn, down the short steps. Choose Buy items, press up once to select the last item, and buy one Pidona Jewel for 500 aurums. Back out of both menus. Return to the inn and ask for a room.

Katarina and Souffle complete this route with ordinary controller inputs from power-on. They hear the servant’s busy response and the man’s comment about Ludwig. The shop charges 500 and the inn offers the regular two choices. The extra choice requires Thomas’s flag. The existing Thomas controller trace reaches the camp supplies, ending its recorded event list at B3E. Reaching this house with Thomas through ordinary play remains open.

## Exact dialogue and quest checks

| Event | Original start | Steam line | Condition and result |
| --- | --- | --- | --- |
| 52D | FB:670D | 65520 | The servant is busy if the Pidona stage is 8–F or Thomas’s flag differs from C. |
| 52E | FB:6724 | 65527 | The servant points to the man in pink. The game sets bit 4 in B6. |
| 52F | FB:6758 | 65548 | With 33=C, B7 below 2 and the B6 hint set, the man recommends a Pidona jewel. The game sets B7 to 1. |
| 530 | FB:6794 | 65561 | The man praises Ludwig when the prerequisites fail. |
| 88A | FC:42C7 | 70242 | The shop runs first. With 33=C, B7=1 and item EC present, the shopkeeper gives the inn clue and increments B7. |
| 86B | FC:3949 | 40244–40248 | The unchanged receptionist checks 33=C and B7=2, leading to 86C. |

The source test checks both languages and the remaster’s commands against the local database. The Japanese reconstruction uses SFC glyphs 22 B1 for 泊 and 9E for へ. Steam’s sentence about the “Pidona jewel” retains lowercase “jewel” in 65548. Both item tables use “Pidona Jewel” for EC. Steam 70242 retains “You're interested in House Claudius's daughter?” followed by “If you wish to learn more, go to the inn and ask for a free night's stay.” The original SFC script handles the last wait in each conversation.

The pub answer fills the final 14-cell row, so the original renderer scrolls the first question line out of view as the answer finishes. The remaining question line and both answer lines stay visible. The shopkeeper’s shorter answer leaves all four lines in view. Each photographed dialogue screen matches every expected Bold pixel. Neighboring captures, including the shop purchase and inn choice, match across each language pair.

## What the assisted tests establish

Each assisted run resumes from its cartridge’s frame 29,157 checkpoint. The only injected change sets flag 33 to C in the low nibble of 7E:F483. Katarina remains the player character. The original interpreter writes B6 and B7 at 7E:F4C5 and handles all transactions. Each recording ends at the offer before choosing a room.

| Route | Flag 33 change | Last B6 / B7 | Balance | Jewel count | Offer |
| --- | --- | --- | ---: | ---: | --- |
| Controller from power-on | None | 0 / 0 | 1,600 | 1 | 882 |
| All three clues | Before servant, 29,159 | 4 / 2 | 1,600 | 1 | 86C |
| Canceled purchase | Before servant, 29,159 | 4 / 1 | 2,100 | 0 | 882 |
| Missed servant clue | Before pub, 31,050 | 0 / 0 | 1,600 | 1 | 882 |

Both Snes9x pairs cover 34,700 frames from power-on and three 5,543-frame assisted continuations per cartridge. On every paired frame the verifier checks buttons, maps, positions, active events, call depth, place buffer, actor name and RNG. Nine full memory samples per route check the lead character, second member, guest count, inventory, purse and quest flags.

Text length changes when the interpreter reaches each flag command. The servant sets B6 at 29,191 in English and 29,206 in Japanese. The pub updates B7 at 31,253 and 31,244 respectively. The shop does so at 33,278 and 33,274. On every affected frame the verifier checks the exact value and matches all the other bytes of 7E:F000–F4FF. The three completed waits precede the original advances at 29,330, 31,420 and 33,450. The same controls reach 86C at 34,285 on all four cartridges.

Adding the separate English room translation leaves the entire ordinary, missed-hint and canceled-purchase traces unchanged. The quest trace first differs on entry to 86C. The greeting waits at 34,310 in English and 34,303 in Japanese. The choices are ready at 34,469 and 34,475. Cursor, limit, message buffer, temporary subcall depth and full memory hashes differ. The route, party and funds remain identical. The [inn study](cinnamon.md) covers taking the room.

## Independent cartridge checks

The five scripts occupy 709 bytes at 53:3BC0–3E84. The preceding 448 bytes are guarded army masks. The overlay checks the original 13:3BC0–3EFF mirror, scans for common direct long references, and uses 133 new markers at 54:0778–07CF. Indirect reads on untested routes remain possible. The overlay leaves the room code and all earlier scripts intact. Mesen checks all 3,072 selectors and 229,379 marker samples on each trial. The four routes reach all 133 new markers.

| Image | SHA-256 |
| --- | --- |
| Corrected Cinnamon | `e245e2ffe25c9815d84ebae3094ef1fc60bca7581ad0deb7f496dd894e3237e0` |
| Cinnamon with clues | `23fb199c7557afc68a9a8123c7045c3cf497ab61850462fb05392ddfc7cfe340` |
| English rooms | `c5be2d1b00d005d6718f14718d24189aa73179894c0e87f46d72a0d63b8f848c` |
| Rooms and clues | `53ff8603fb842937f5204c650f310fa8684c5f96da4d1894779e0c0881d11252` |

For fresh recordings choose new output folders. The second comparison uses the first pair as its reference.

```sh
python3 -B - <<'PY'
from tools import pidona_clue as q
base = q.SOURCE.read_bytes()
first = q.ROOT / "repeat"
q.record(first, base, q.build(base))
print(q.write(first))
second = q.ROOT / "repeat-rooms"
q.record(second, *q.rooms_pair(), parent=q.ROOMS_PARENT, candidate=q.ROOMS_SHA)
print(q.verify(second, rooms=True))
print(q.compare_rooms(second, first))
PY
python3 -B -m unittest discover -s tests -p test_pidona_clue.py
```
