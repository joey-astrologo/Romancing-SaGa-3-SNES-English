# Making room for more events

[Harbor](preview-harbor.md) keeps the current 4 MiB layout. The script pools have 4,104 verified bytes left across seven gaps. The largest is 1,536 bytes. There are 1,184 immediately before event 852 and 21 empty rows in the directory. These totals exclude other padding in the cartridge. A row holds a two-byte ID, a three-byte address and a two-byte end offset. The current index also has a separate limit of 256 rows because it stores one byte per group.

## Compressing individual events

[The encoder](../tools/event_storage.py) tested all 48 relocated events outside the four-event pilot. Each stream begins independently so the selector could load any event without decompressing its neighbors. A zero ends a stream. Values 1–127 introduce that many literal bytes. Values 128–255 copy 3–130 bytes from an earlier little-endian offset in the same output, allowing overlap. The encoder minimizes the length under those rules. Short scripts can grow.

| Measurement | Bytes |
| --- | ---: |
| Current event data | 24,568 |
| Compressed streams | 23,074 |
| Test program including reset code and padding | 104 |
| Difference after test program | 1,390 |
| Largest decompressed script | 2,466 |

The [65816 program](../asm/event_storage.asm) starts at reset in a disposable cartridge. [Mesen](../tests/mesen/event_storage.lua) records every input end, output length and byte, and checks the stack and adjacent guard bytes. Python matches the output against Harbor. The result measures this format only. The test uses scratch memory at 7F:2000 while the game is stopped. Gameplay would still need safe memory for active and nested scripts, handling for the return stack, marker routing, metadata and timing checks.

## Moving the event directory

The [ExHiROM experiment](../tools/directory_trial.py) duplicates the 4 MiB cartridge to preserve mirrored code and vectors, updates both headers and checksums, and moves the 364-byte directory from ED:FC00 to 41:0000. It blanks the former directory and redirects the four long-address operands of the indexed lookup. The index and event bodies stay in their current locations. This tests a specific CPU address. The rest of the added banks have no blanket clearance for writing.

Mesen reads all 3,072 IDs, yielding the same 52 relocated and 3,020 original destinations with at most four comparisons. The test checks reads at the new directory and verifies the CPU registers on return. On bsnes, bsnes 2014 Accuracy and Snes9x, the ordinary expanded cartridge reproduces the 4 MiB image’s Julian opening, Prepare save and fresh reload. All 57 screenshots, recorded state samples and SRAM files agree. The test image SHA-256 is `3ec8384e37a4a8731bf13131a078230f5ed4f8c6578f147f96322fcb169d99f8`. It is created in memory and used in temporary directories.

**Recommendation** — Try running one whole translated event from a new bank next. Verify the English draw markers, nested calls, bank and return addresses, text timing, saves and hardware behavior before committing to that layout. Plan a larger index alongside this work. Individual event compression gave about 5.7% after the test program and still needs runtime support. Neither experiment changes the playable ROM.
