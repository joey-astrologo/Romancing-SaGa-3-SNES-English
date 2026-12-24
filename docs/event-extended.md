# Extended commands in the Japanese event archive

The [reader](../tools/event_extended.py) adds fourteen fixed operand formats to the byte-for-byte Japanese Rev 1 rebuild. Its evidence comes from the local interpreter. No emulator was run for this study. The default gameplay decoder still rejects these forms.

The original decoder first stopped on an unknown `4F` selector in 63 records. Adding only these formats and the two-entry gate lets **62 events, 1,639 instructions and 3,126 bytes** round-trip. Event `99D` then reaches a separate `0F` at file offset `3C7B97`. An independent primary-command format is required there. All fourteen supplemental forms appear in the 62 successful records. Three of them, `4F00`, `4F02` and `4F11`, occur after another previously unsupported command.

## Reading the interpreter

All addresses below use CPU bank C0. The dispatcher at `1BC6` subtracts `20` from commands in the primary range and doubles the index into `3AD6`. The final table word at `3B34` sends `4F` to `1C8F`. That routine advances the script cursor at direct-page `78` to the selector, masks it to one byte, doubles it and jumps through `3B36`. Thus the handler enters with the cursor **on the selector**. Each operand must be counted separately from the ordinary one-byte advance at `1C7A`. A word load followed by masking to eight bits can consume just one byte.

The module checks each selector pointer and the complete corresponding handler against Rev 1. It also checks the dispatchers, exits and shared code paths listed in `PATHS`. The sizes below exclude the two command bytes. The descriptions explain operand boundaries without assigning complete gameplay semantics.

| Command | Entry | Operand bytes | Evidence |
| --- | --- | ---: | --- |
| `4F00` | `1D05` | 1 | Fetches an index, resolves a pointer via `7E:C83A`, formats a byte and enters the buffer at `3245`. |
| `4F02` | `1E17` | 1 | The same indexed pointer supplies a byte for eight binary digits. The output loop reads no further script bytes. |
| `4F03` | `1C9F` | 2 | One index selects a pointer. A second byte is stored through that pointer. |
| `4F10` | `29A1` | 0 | Subtracts a word in `EF00` from `7E:F31A` with a floor of zero, then advances. |
| `4F11` | `30A3` | 0 | Reads `D2F2` and joins the name lookup at `30EA` after the alternate script fetch. |
| `4F12` | `3149` | 1 | Reads one index into `EF00`, takes the low byte, and looks up an eight-byte record in `FD:0A80`. |
| `4F16` | `2EED` | 1 | Reads a range byte before calling `0733`. The result selects advance or transfer. |
| `4F18` | `1DA0` | 1 | Resolves an indexed pointer and formats the referenced word in four parts before entering `3245`. |
| `4F20` | `287D` | 2 | Two separate low-byte indices select a source at `7E:F46A` and destination at `EF00`. |
| `4F41` | `22C0` | 1 | After display services, reads one byte and writes it to `00:212C` and `D009`. |
| `4F42` | `2AF3` | 0 | Compares party fields and chooses `2B6C` or `2B66`. The next two pairs are alternative entry points. |
| `4F4A` | `24C7` | 0 | Calls the service at `0999` and exits via `1C7A` without a script fetch. |
| `4F4D` | `22D8` | 2 | Reads a little-endian word and advances over its second byte. The low and high bytes are written to `00:2122`. |
| `4F57` | `2BEE` | 1 | Searches bag and equipment by item ID. Both success exits and the miss exit advance normally. |

## Boundaries that matter

**Item removal.** The branch at `2C01` goes back to `2BD9`, which decrements the stack and optionally calls `2DB3` to compact the bag. The branch at `2C1E` goes back to `2BE4`, which clears the equipped slot and restores X. Both jump to `1C7A`. The unsuccessful search reaches the same exit at `2C33`. In event `A98`, `4F 57 74` at `FC:A292` is followed by a separate call to event `AA2`. Treating removal like the earlier inventory check `4F0F` would misclassify that pair. The extension recovers 22 such commands.

**Conditional transfer.** At `2EED` the handler for `4F16` advances once, reads and decrements the byte, and calls the random-range routine. Zero returns through `1C7A`. A nonzero result is added to `D51B` and passed to `1B4C`, which installs another event's cursor and limit. There is no inline destination table to consume. In event `001`, both `4F 16 06` and `4F 16 07` occupy three bytes. The following `4F 11` leaves the glyph `E7` intact. The archive preserves the two transfer instructions without inferring their runtime targets.

**Entry slots.** Only `4F42` uses the supplemental two-entry gate. The path through `2B66` advances twice before joining `2B6C`. Both paths inspect the selected pair for an event ID or inline instructions. In `4EA`, the entries at `FB:5267` and `FB:5269` are both skips. Tests reject an alternate entry that would split an operand.

**Buffered output.** Several commands end at `3245`, which saves the next script position and switches to a temporary buffer at `7E:D56D`. The lengths of the resulting displayed strings are outside this study. The archive also leaves the two queued action tables in `BFB` intact. Its final four records `BFC` through `BFF` each hold one four-byte `4F03` instruction.

## Recheck

`event_extended.forms(rom)` returns a fresh dictionary of formats for `windows.Program(..., extra_forms=..., extra_gates=event_extended.GATES)`. The caller verifies the original ROM identity. The supplemental reader checks the relevant interpreter code and exposes `TRANSFERS` as a warning about the conditional event change. The default decoder is unchanged, and `Program.analyze` rejects programs with archive-only formats. These checks cover byte boundaries and exact reassembly. They establish no additional window behavior, reachability, translation approval or relocation safety.

Run `python3 -B -m unittest discover -s tests -p test_event_extended.py` for pointer and code mutations, truncated operands, split gate destinations, representative Japanese events and the isolated coverage count.
