# Running translated events from added ROM space

The [directory experiment](harbor-storage.md) showed that an ExHiROM cartridge could look up event addresses in a new bank. This trial also executes two whole events in the added space. It uses final Harbor as its control. [Summit](preview-summit.md) still ships as a 4 MiB private test image.

## What moved

| Event | Old CPU range | New CPU range | Bytes | English markers visited |
| --- | --- | --- | ---: | ---: |
| 84C, Sinon tavern | E1:6000–69A1 | 42:6000–69A1 | 2,466 | 133 |
| 510, nested calls | E1:6CEE–6F81 | 42:6CEE–6F81 | 660 | 11 |

The [builder](../tools/event_bank.py) copies both events verbatim, fills their old locations with FF, removes their old marker bits, and changes only their bank bytes in the relocated directory at 41:0000. Offsets and exclusive ends stay fixed. The unchanged neighboring event 40D starts precisely at E1:6F82. The comparison tracks the cursor and its saved limit to distinguish the end of one script from the start of another.

The [new dispatcher](../asm/event_bank.asm) reads a 4,096-byte bit map at 41:4000 for the lower 32 KiB of bank 42. The first attempt routed an unmarked character back through the new hook and stalled. The corrected routine tests the bit locally and sends a miss directly to the original compositor. A [CPU sweep](../tests/mesen/event_bank.lua) checks 73,730 cursor positions across the new range, disabled rendering mode, the old E1 pool and both boundaries. The separate selector sweep checks all 3,072 event numbers.

## Evidence

- On bsnes, bsnes 2014 Accuracy and Snes9x, ten screens per core on Julian’s route match Harbor byte for byte. They show the tavern exchange. The two cores exposing work RAM also report the same script offsets in bank 42. The 27 additional save and reload captures and all SRAM bytes match on those cores and bsnes.
- Two assisted Mesen replays compare 2,287 call records and 9,748 window records against Harbor. Only relocated bank values change. In event 510, four outer returns resume at 42:6CF0, 42:6D03, 42:6D59 and 42:6D88. All 80 recorded dialogue tile buffers match and every relocated English marker was visited.
- The assisted full-screen PNGs can differ in animation and scene pixels. Their checks compare text tiles, interpreter state and timing. The controller-only comparisons require identical screenshots. Hardware testing and a larger directory index remain open. This trial does not establish that every address in the added region is safe for new data.

## Reproduction

Use the [Harbor runner](regression.md#harbor-preview) to produce a reference if the original captures are unavailable. With a different reference directory, pass it using `--reference`.

```sh
python3 -B -m tools.event_bank
python3 -B -m tools.event_bank --recheck work/summit1/expanded
```

The [replay report](../work/summit1/expanded/results.json) identifies the experimental cartridge by SHA-256. Its data lives in temporary emulator directories. The playable export includes none of the experimental mapping changes.
