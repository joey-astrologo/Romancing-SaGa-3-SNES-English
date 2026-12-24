# Testing all three script pools with Linden

The [previous expansion experiment](aspen-expansion.md) used Birch. This [new run](../tools/linden_expansion.py) starts from the complete 4 MiB [Linden cartridge](preview-linden.md), including the forest panels, growth messages and altered camp script. The experimental 8 MiB image stays separate from the playable ROM and IPS.

| Source | Test bank and addresses | Events | Bytes | English markers |
| --- | --- | ---: | ---: | ---: |
| E1 | 42:6000–7F64 | 16 | 8,037 | 430 |
| EF | 43:6000–7F92 | 16 | 8,083 | 362 |
| ED | 44:5FBF–7FF2 | 15 | 8,244 | 759 |
| Total | | 47 | 24,364 | 1,551 |

The remaining five table entries stay in their original banks. Event 636 accounts for the other 64 markers. The expanded image has SHA-256 `1f5f36964dc74674996973a9067de65f8aa796bee039b2c5583c8ef6f1859a93`.

## Why the camp matters

The supplies advice adds 72 bytes and 15 marked text blocks. The 852 call now reaches 853 at 43:7414. Its live name lookup starts at 43:74CF and resumes at 43:74D1. The wait has moved to 43:7533. The routine at 45:0000 must recognize the new bank and preserve the new return address. The default name reads all 192 graphics bytes at 45:0100. The edited three-byte and eight-byte names take the native renderer. Each of those three checks compares 35 dialogue pages and the separate name buffer against the 4 MiB build.

The first recording omitted ten trace entries for the two earlier Monika lookups. Its observer came from the Birch experiment. The corrected [Linden observer](../tests/mesen/camp_aspen.lua) also watches 44:64FF and 44:68D3. The verifier uses the new [default](../work/linden1/expanded/assets-linden/default/trace.tsv), [three-byte](../work/linden1/expanded/assets-linden/renamed/trace.tsv) and [eight-byte](../work/linden1/expanded/assets-linden/custom/trace.tsv) traces and requires exact equality after address mapping.

## What the comparison checks

- The [real directory](../work/linden1/expanded/selector/lookups.tsv) has 52 replacements and 3,020 native resolutions. A [fully populated test directory](../work/linden1/expanded/stress/selector/lookups.tsv) exercises all 3,072 slots as hits. Both use one probe per lookup.
- The marker sweeps check 242,690 cursor positions. The 47 Mesen replays cover all 1,551 relocated markers across 14,792 call entries, 133,721 window entries and 479 dialogue page buffers. The verifier maps the script addresses and checks frame numbers, calls, window operations, inventory and tiles.
- Snes9x, bsnes and bsnes2014 Accuracy compare Julian’s field route and a save and reload with the 4 MiB version. The checks cover 57 images, emulator state samples and SRAM bytes.
- The [layout check](../tools/aspen_expansion.py) still rejects an occupied EF overflow range. A marker there would collide with bank 43. Leave the 1,536-byte gap unused until those destinations are independent. Hardware tests are also pending.

The [recorded results](../work/linden1/results.json) include the expanded observations. The [Linden verification command](regression.md#linden-preview) recreates both images and compares their respective recordings.
