# Running all three primary script pools in ExHiROM

The [Aspen expansion study](../tools/aspen_expansion.py) uses the frozen 4 MiB Birch build, SHA-256 `256dba80616d44a6b465fab1bed3f142adfc8940486c33a375714dbcb8834a63`. It constructs a separate 8 MiB image in memory. It makes no changes to the playable Aspen cartridge, latest build or patches.

## What moved

The [Birch experiment](birch-expansion.md) already exercised the first two pools. This trial also moves the full ED pool, including the beginning of event 852 in the overflow region. Script bytes and low addresses stay identical.

| Original contents | Trial addresses | Events | Script bytes | Marker bits |
| --- | --- | ---: | ---: | ---: |
| E1:6000–7F64 | 42:6000–7F64 | 16 | 8,037 | 430 |
| EF:6000–7F4A | 43:6000–7F4A | 16 | 8,011 | 347 |
| ED:5FBF–7FF2 | 44:5FBF–7FF2 | 15 | 8,244 | 759 |
| Total | | 47 | 24,292 | 1,536 |

Event 852 begins at 44:5FBF. The 65 bytes before 44:6000 include 11 English markers. The reader at ED:FE00 now compares the second bank with 44, keeping its original page and overflow paths. Thirteen first-level name checks in the camp scene now recognize 44. A separate second-level test recognizes the caller in 43 when 852 calls 853. The two comparisons against the character bytes 29 ED still use their original values.

Five other entries in the direct table keep their original destinations. These include Robin's first event, 636 at E1:AA00, and the four early pilot records. The 64 markers outside the three relocated pools still refer to 636. The [marker test](../tests/mesen/aspen-markers.lua) covers every low word in bank 44, the excluded text mode, the former ED pool and both potential aliases of the EF overflow area. Together with the earlier sweeps this covers 242,690 cursor positions.

**Keep EF:8800–8DFF unallocated in this layout.** The old EF bitmap page now responds to 43, including its overflow check. The builder rejects active EF overflow markers and verifies the old data remains untouched. The probe tests all 1,536 offsets in both banks as negative controls. Restoring this capacity would require separately routing the two banks or giving EF an independent overflow test.

## Code and graphics

The experiment tests executable code and tile reads using the real Monika name in the nested 852 → 853 call. The hook at FA:5B3C jumps to 45:0000. The 109-byte routine compares the caller's bank, offset, end and default name bytes, then reads three 64-byte Bold blocks at 45:0100. The old code at ED:CE80 and masks at ED:CF40 are filled with FF in this experiment. The [asset probe](../tests/mesen/aspen-assets.lua) records every call, every graphics byte and any stale accesses to the old locations. It reuses the same name substitutions and restoration steps as the Birch controls.

| Additional allocation | Bytes | Purpose |
| --- | ---: | --- |
| 41:0000–3BFF | 15,360 | Direct table, five bytes for each of 3,072 event numbers |
| 41:4000–4FFF | 4,096 | Bank 42 marker bits |
| 41:5800–5840 | 65 | Additional marker dispatch |
| 45:0000–006C | 109 | Nested Monika renderer |
| 45:0100–01BF | 192 | Three graphics blocks |

All three extra camp replays matched their 35 Birch page buffers apiece. The [default name](../work/aspen-expansion/final/assets/default/asset.tsv) reached the new code 16 times and read the 192 graphics bytes in order. The [custom name](../work/aspen-expansion/final/assets/custom/asset.tsv) reached the code 21 times and the [alternate name](../work/aspen-expansion/final/assets/renamed/asset.tsv) 16 times. Both edited names bypassed the default graphics. None of the replays entered the old routine or read its former graphics.

For future transfers, reserve complete lower-half intervals before placing any routine or graphics. The builder checks all 4 MiB of added storage against the original mirror, allowing changes only in the listed intervals, the three script ranges and the duplicate header. No interval crosses the middle of a bank. Addresses such as 45:01C0 onward have no allocation in this experiment. A future use still requires its own access survey, hook and transfer tests. The old ED intervals also need that review before reuse. Physical hardware and full-game coverage remain open.

## Timing and replays

Keeping the optional hit NOP from Willow made confiscation in 40D occur one frame late. The [first run](../work/aspen-expansion/full/extra40D/trace.tsv) shows frames 11679 and 11680. The [unpadded reader](../work/aspen-expansion/final/extra40D/trace.tsv) restores both original ticks at 11678 and 11679 and matches the 17 page buffers. Separate two-, eight- and sixteen-NOP samples matched on this route too. The results support using the original direct lookup here. They do not establish a general timing rule for other placements.

The [real lookup table](../work/aspen-expansion/final/selector/lookups.tsv) returned all 52 replacements and preserved 3,020 native resolutions. A [synthetic table](../work/aspen-expansion/final/stress/selector/lookups.tsv) exercised all 3,072 slots as hits. Each lookup required one probe. The latter sweep checks the selector alone and never enters synthetic event bodies.

The [final run](../work/aspen-expansion/final/results.json) used the unpadded image with SHA-256 `d3bf954e5c2a4321cd8b1601efb2826fb2cd461cfea3d7f226c041502dd12da6`. All 47 Mesen replays matched Birch after mapping the relocated addresses. The comparisons covered 14,792 call log entries, 133,765 window log entries and 479 dialogue page buffers. The recorded paths reached every one of the 1,536 relocated markers. The field, save and reload checks matched all 57 images, core states and save bytes across Snes9x, bsnes and bsnes2014 Accuracy.

Run the seven focused tests with `python3 -B -m unittest discover -s tests -p test_aspen_expansion.py`. With the local cartridge, build tools, Birch recordings and emulators available, run `python3 -B -m tools.aspen_expansion` to capture a fresh trial. The default comparison uses `work/birch2`. Recheck retained files with `python3 -B -m tools.aspen_expansion --recheck work/aspen-expansion/final`.
