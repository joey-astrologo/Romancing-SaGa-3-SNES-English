# Moving a complete event pool

The [Maple preview](preview-maple.md) remains 4 MiB. Two separate 8 MiB ExHiROM experiments build from the same verified Maple image. Neither experiment changes the exported IPS.

| Lookup | Moved events | Script bytes | English markers | Replayed dialogue pages |
| --- | ---: | ---: | ---: | ---: |
| [Direct table](event-direct.md) | 2 | 3,126 | 144 | 80 |
| [Indexed table](../tools/maple_expansion.py) | 16 | 8,037 | 430 | 184 |

Both experiments check all 3,072 event numbers, 73,730 marker probes and 57 field, save and reload images across Snes9x, bsnes and bsnes2014 Accuracy. The direct experiment also tests a full table of synthetic destinations. The [replay results](../work/maple1/results.json) list the two runs under `expanded` and `pool`.

## Indexed table

The script pool at E1:6000–7FFF contains 16 events. The experiment moves each occupied span to bank 42 with the same low address. It clears those source spans, installs an expanded marker map and moves the indexed directory to bank 41. The destination retains the existing mirrored bytes in the unused 155-byte tail. The trial checks complete calls, windows, stock and slot records, the original frame numbers and all dialogue tile dumps. It adjusts the bank only for pointers and event entries that actually moved.

## Why keep lookup selection open

A third experiment combined all 16 moves with direct lookup. In [event 40D](../work/maple1/direct-pool/extra40D/trace.tsv) the confiscation began at frame 11679 and ended at 11680. [Maple](../work/maple1/matrix/extra40D/trace.tsv) and the [indexed trial](../work/maple1/pool/extra40D/trace.tsv) used 11678 and 11679. The item bytes matched and both scripts returned on the same frame. The strict timing comparison rejected the direct version.

Four extra runs reproduced the original timing with the expanded directory alone, direct lookup alone, direct lookup and two moved events, and indexed lookup with the entire pool moved. These observations isolate the failing combination on this replay. They do not establish the precise CPU cause. Before adopting a larger cartridge, check the direct lookup timings, the other event pools, physical hardware and the mapping of every proposed storage region.
