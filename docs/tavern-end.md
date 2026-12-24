# The end of the Sinon conversation

[View eight Mesen screenshots](../work/tavern-end.html) · [Play the pilot](playtest.md) · [Full event map](tavern.md)

Julian, Ellen, Khalid and Monika see the final five pages. Sarah and Thomas leave for the kitchen before Julian mentions the ship. Both paths now play event `84A` entirely in English with default names. The next events, `84B` and `84C`, are in Japanese.

## What changed in the script

Steam line 59872 omits Loanne and adds a third pause. The [compiler](../tools/tavern_end.py) adapts the invitation to restore the place and keep two pauses. Line 59891 puts Julian’s name back into Ellen’s answer. The first page ends after “I don't mind going with you...” so her qualification lands on the next press. An edited Julian name still comes from the original keyboard.

| Japanese pause | Pilot pause | What to check |
|---|---|---|
| `FC:1AD3` | `FC:E768` | Julian’s earlier text scrolls up. Loanne ends the bottom row. |
| `FC:1AED` | `FC:E7D5` | The invitation fills four rows. “So what?” stays above it. |
| `FC:1B03` | `FC:E812` | Ellen’s window grows from 9 × 3 to 14 × 4. |
| `FC:1B2F` | `FC:E89F` | Ellen addresses Julian. All eight custom characters and the comma must fit. |
| `FC:1B5D` | `FC:E937` | The reply scrolls. Both windows close before the jump to `84C`. |

The place and player lookups run 14 frames and one frame later respectively within their pages. Every pause and both exits keep the previous build’s timing. The longest new row uses 191 of 224 pixels including the outline. Nine unused draws in the reply use the interpreter’s short skip so the two windows stay within the tile pool even with an edited name.

## Placement

The 1,341-byte event copy occupies `FC:E400–E93C`. The [renderer](../asm/room.asm) at `FA:5B10` uses 774 bytes, leaving ten before the directory. The original Japanese event stays intact. The new J brings Bold to 44 characters.

The four entries at `ED:C7E0–C7FF` hold the return cursor, four default bytes and first block index for Yarmouth, Myules, Loanne and Julian. The renderer checks the return address, length and spelling. An eight-character name beginning with the default four characters uses the native renderer and a separate comma. The 26 blocks at `ED:C800–CE7F` include eleven for the ship passage, seven for Thomas and Ellen, and eight for Loanne and Julian. The font begins at `ED:D000`.

## Reproduce the checks

Use a passing [ship run](ship.md#repeat-the-checks) with its individual replay folders.

```sh
python3 -m unittest discover -s tests -v
python3 -m tools.ending_check "<passing ship directory>" --jobs 8
python3 -m tools.build --latest
```

The [suite](../tools/ending_check.py) compares 45 paired cases and 334 screen references. The tavern checks include 118 Mesen captures on the updated build plus the moving kitchen window on each run. The new pages also have tile maps, font reads, name stack returns and complete pattern checks. Each window must stay intact while the other one scrolls.

Six additional runs on bsnes, bsnes2014 Accuracy and Snes9x compare Julian before and after the change through frame 6500. The exit pixels must agree. Accuracy and Snes9x also check the cursor and event bounds. The 36 save sessions exercise Katarina’s choice and fresh reloads. Two CPU sweeps cover all 3,072 IDs each. Physical hardware and later progression still need testing.
