# Direct lookup with the entire E1 pool

[Willow](preview-willow.md) stays at 4 MiB. The [expansion trial](../tools/willow_expansion.py) builds a separate 8 MiB ExHiROM image in memory. It moves the same 16 events as the [Maple experiment](maple-expansion.md) from E1 to bank 42 and uses the [direct table](event-direct.md) in bank 41. The move accounts for 8,037 bytes and 430 English markers. The full original E1:6000–7FFF range is empty in the trial.

## Arrest timing

In the Maple experiment, switching to direct lookup with the full pool moved delayed confiscation by one frame. The [selector](../asm/event_direct.asm) now has an optional two-cycle NOP after writing the destination end pointer on a hit. The misses keep their original instructions. Builds without the option use the earlier code.

| Event 40D replay | Seizure begins | Next frame |
| --- | ---: | ---: |
| [Maple, full pool and original direct lookup](../work/maple1/direct-pool/extra40D/trace.tsv) | 11679 | 11680 |
| [Willow, 4 MiB](../work/willow5/matrix/extra40D/trace.tsv) | 11678 | 11679 |
| [Willow, 8 MiB with adjusted direct lookup](../work/willow5/expanded/extra40D/trace.tsv) | 11678 | 11679 |

We tested the timing change on Maple first. A [delay sweep](../work/willow/try.log) produced both matching and late results as the instruction count varied. The extra instruction restored the observed timings on both cartridges. The precise CPU cause remains open.

## What the experiment checks

- The real directory covers all 3,072 event numbers. It redirects 52 and leaves 3,020 on their original paths. A second, synthetic directory redirects all 3,072. Both tables take one probe per number.
- The marker tests examine 73,730 cursor positions. The 16 replays check 184 dialogue pages, including script calls, window timing, moved addresses and tile data.
- The field, save and reload comparisons cover 57 images across Snes9x, bsnes and bsnes2014 Accuracy.

See the [results](../work/willow5/results.json) under `expanded`. The trial SHA-256 is `b97ed6add0f89f47b99212a249ecd4c40648c5c180bcf2dbacb9dad1dd2b7b43`. Other pools, the complete storage map and physical hardware still need checking before adopting an expanded cartridge.
