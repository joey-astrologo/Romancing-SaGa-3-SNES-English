# Thomas’s invitation and the moving kitchen window

[View the ten screenshots](../work/kitchen.html) · [Play the pilot](playtest.md) · [Original event map](tavern.md)

The kitchen reference translates the shared part of Sinon event `84A` through the first route split. Sarah and Thomas go to the kitchen in `84B`. The other four routes stay with Julian and Ellen. The [current build](ship.md) also translates Julian’s news and Ellen’s first reply.

## Wording and layout

The [compiler](../tools/kitchen.py) checks the Steam text and controls at lines 59793, 59803 and 59818. The Steam question needs 153 pixels. The follow-up sentence needs 266 pixels of type with only 13 draws of 16 pixels available. To keep the original font width, two button presses and automatic walk, the SFC version uses shorter wording. These edits are open for proofreading.

| Moment | SFC text | Width including outline |
|---|---|---|
| Thomas calls Sarah | Sarah, | Name spans 31 px, comma starts in the next block |
| First pause | won’t you come with me? | 131 px |
| Second pause | I could use your help | 111 px |
| | making us a meal. | 92 px |
| Walking | Sir, may we use | 83 px |
| | your kitchen, please? | 112 px |

Each row has 144 pixels. The question occupies all nine blocks and wraps automatically. The first test exposed an extra scroll that erased the question and delayed the second pause by two frames. The SFC code now skips a blank block with `4E 01 50` in the original newline frame. The second pause shows the question and both lines of the answer. The row break in the answer comes after seven blocks instead of eight. Only one dispatch moves by two frames. Both pauses and all three actor turns keep their original times.

The stock `4A 02` command still reads Sarah’s name. In this event the first saved script cursor returns to `FC:E59C`. The [renderer](../asm/room.asm) checks that return address, event and bank before reusing the opening’s default Sarah masks. Names with a matching prefix and a different length retain their Japanese glyphs. An eight-character name occupies 112 pixels before the comma. English name entry remains open.

## Placement and checks

The copied event occupies `FC:E400–E782` inclusive. The 899 bytes include both branches and the remaining Japanese conversation. The original event and the 42 Bold glyphs stay intact. The first and second pauses are at `FC:E5DF` and `FC:E622`. The moving text ends at `FC:E673`, before the original walking commands and `2B 20` wait. The renderer occupies 639 bytes at `FA:5B10`. The 4 MiB pilot has checksum `8491`.

Use a passing [exchange run](exchange.md#repeat-the-checks) with the individual replays still present.

```sh
python3 -m unittest discover -s tests -v
python3 -m tools.kitchen_check "<passing exchange directory>" --jobs 8
```

The [suite](../tools/kitchen_check.py) checks the 41 established cases and three extra pairs for unedited Thomas, unedited Ellen and an eight-character Sarah entered through the keyboard. Mesen checks 103 tavern captures on the new build plus a later moving frame on each of nine runs. It compares the full text tile patterns, Sarah’s name reads, the 128 extra Latin mask reads, operation timing and both event transfers. The moving frame is taken 23 frames after the first walking capture. The check bounds the position, then aligns the complete text, border and speaker tail.

bsnes, bsnes2014 Accuracy and Snes9x replay Julian on both builds. All three show the invitation at frame 5699, the scrolled page at 5724 and the kitchen request at 5797 and 5820. The window moves from (78, 137) to (56, 143) on this schedule. Accuracy and Snes9x also check the event, script address, end pointer and name buffer. Save testing covers nine writes and 27 fresh loads after Katarina’s choice. Two CPU sweeps exercise all 3,072 event IDs on the playable and synthetic directories. Physical hardware testing remains open.
