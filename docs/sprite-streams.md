# Protecting battle sprite data

The original cartridge uses a 256-entry graphics table at E2:8000–82FF. An FF byte in these streams paints eight set bits in one plane. Treat the whole table and its data through E3:F452 as occupied. A run of identical bytes can still be live graphics, even if every startup test left it unread.

The [stream auditor](../tools/sprite_streams.py) checks the original Rev 1 digest, the complete loader at C1:A9F4–ABF8 and every table byte. It decodes the original streams to establish their exact boundaries and then checks every changed record against those boundaries. A different literal fails even when the tile length remains valid. A changed pointer or loader fails before analysis.

## How the boundaries were derived

* C1:AA99 multiplies the byte at 0D66 by three, looks up the 24-bit little-endian pointer in E2:8000 and stores it at 1047.
* C1:A9F4 and C1:AA2A request 32 tiles of 16 bytes. C1:AA60 and C1:AAC3 request 32 tiles of 24 bytes. C1:AB05 and C1:AB5B read the latter format in paired or split loops. These routines set 0D69 to the per-tile output size.
* C1:ABC6 resets the output index for each tile. A nonzero source byte is literal. Zero introduces an eight-bit repetition count of zero bytes. A count of zero would wrap the decrement loop to 256 writes. The native decoder compares the output index for equality after each run. Overshooting the boundary can make it keep reading and writing far beyond the intended tile.
* IDs 00–3F each decode exactly as 32 × 16 bytes and 40–FF as 32 × 24 bytes. Of 256 original streams, 254 end exactly at the next pointer. ID 63 ends at E2:FFFE, leaving two FF bytes before the next bank. The final ID ends at E3:F453, exclusive. This gives 94,545 compressed bytes and 180,224 decoded bytes.

The only authorized English graphics in the table come from the [Miss and Stun](../tools/popup_english.py) and [Blind](../tools/popup_status.py) builds. They replace four records within IDs 5D and 5F. The auditor accepts the original pair, the exact earlier Miss/Stun pair or the exact full set. It compares both complete streams as a pair and checks every tile boundary. Rowan has the full set.

## What failed and how it was corrected

In a discarded standalone trial the first 43 bytes of the lower wallet message occupied E3:65DB–6605, within stream A9 (E3:6444–670E). The same problem reproduced in the combined trial. Both froze before Julian's first command. On the assisted formation 10 route, frame 10424 read every one of those bytes. The original read literals at C1:ABD1. The substituted bytes sent control to C1:ABE3, which fetched a run count. The machine reached 00:FFA6 by frame 10440 and remained at 00:FFAA on later samples.

Moving the strip to EB:07D0 restored that encounter. The subsequent static check found eight older damaged streams on Hazel. Every one contained at least one invalid tile. These findings establish corrupted data. The player routes that load each of those older records have not all been identified.

| ID | First byte | Last byte | Changed bytes in Hazel |
| --- | --- | --- | ---: |
| 0D | E2:9569 | E2:9737 | 68 |
| AA | E3:670F | E3:69BE | 153 |
| B1 | E3:7536 | E3:781B | 189 |
| B2 | E3:781C | E3:7AC6 | 56 |
| DB | E3:C18A | E3:C397 | 112 |
| E0 | E3:CC72 | E3:CF1C | 146 |
| E1 | E3:CF1D | E3:D1B5 | 73 |
| E3 | E3:D4A8 | E3:D738 | 31 |

The revised wallet avoids the entire table. Its isolated 9800–11420 replay against Hazel matched command records, party snapshots, and all VRAM and OAM samples at 10560, 10680, 10980 and 11340. The read observer found no reads from the revised wallet allocations during that interval. The combined [Rowan repair](../tools/rowan_rescue.py) also moved the older code and masks and restored their original stream bytes. Rowan `30cd4df8…` passes strict analysis with only 5D and 5F approved. This check covers the specified table. Other game data has separate storage and playback checks.

## Reproduction

The last command lists the original physical start, exclusive end and output bytes per tile. Inspection mode reports unapproved changes for historical builds. Use the default strict mode for release checks.

```sh
python3 -B -m unittest tests.test_sprite_streams
python3 -B -m tools.sprite_streams work/hazel2/test.sfc --inspect
python3 -B -m tools.sprite_streams work/rowan3/test.sfc --ranges
```
