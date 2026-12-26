# Three batches on Azalea

[Combined comparison](../work/iris-pilot/index.html) · [Verified results](../work/iris-pilot/verified.json) · [Progress](../work/cumin/progress.html)

The pilot combines [Yarmouth](../work/freesia/final/index.html), [government choices](gardenia.md) and [the Evil Ogre panels](dahlia.md). The earlier Katarina name repair is a separate [Iris study](../work/iris-rescue/final/index.html).

## What the measurements mean

| Change | Steam records added | Additional scripts with English | Evidence |
| --- | ---: | ---: | --- |
| Yarmouth | 36 | 6 | 40 distinct records in seven scripts, including four existing records from 631. Eleven paired comparisons cover 582 marked blocks. |
| Government choices | 31 | 12 | 18 labels in 31 distinct Steam records. The surrounding explanations remain Japanese. |
| Evil Ogre | 0 | 0 | One enemy name on two panels. Counted in battle graphics. |
| Combined | 67 | 18 | 668 distinct Steam records in 237 field scripts. |

The eight-opening audit still refers to Cumin. Katarina’s 39,700-frame Yarmouth route starts at power-on. The seven extra voices and a separate alternate reply use temporary state. Julian’s approach to the throne matches across 136,827 frames. The menu checks change flags and compare 39 scenarios. Both battle routes are ordinary controller replays. The separate early Military cancellation can finish two frames earlier with Mercenaries unavailable. No selection changed.

## Approved Iris build

[Private ROM](../build/latest-build/RS3-English-Iris-ExHiROM.sfc) · [IPS for the unheadered Japanese Rev 1 ROM](../build/latest-build/RS3-JP-v1.1-to-English-Iris-ExHiROM.ips) · [Final recording](../work/iris-pilot/approved/verified.json)

The final ROM hash is `a3443179090b58302a8a4a4959e9a95e898940bc12139a52602745113f5e081d`. Its IPS hash is `cf5e5cd24a81d818c647ecd16108c065f7d5837087412a19af96e6b7207c358b`. Use a new save filename. Apply the patch once to the [Japanese source](hardware-azalea.md). Run `python3 -B -m tools.iris_stage --stage` to verify and export both files. The owner deferred hardware checks until a later milestone.

The [spacing study](../work/freesia/beats/index.html) shows a partial final letter for 22 frames during the third laugh. The owner chose B, four pixels between laughs. Four position bytes and the mirrored cartridge checksums changed. A new 39,700-frame replay and nine transition images verified the final build. The full matrix below covers its immediate parent. The candidate excludes the separate Fatima experiment.

## Timing and rework

Work started around 23:14 EST on December 25. The combined image was built around 23:26. Integrated route and safety verification finished around 23:31. The 22-test regression run finished around 23:34. These are overlapping intervals. The first combined evidence took about 17 minutes, with another three for the report and regression pass. No user decision stopped independent work. Additional polish and packaging time is separate.

The broad boot, routing and save recording ran once on the combined pilot, taking roughly four minutes alongside the focused replays. Both a failed trial and the preceding Azalea milestone had separate safety runs. Avoid starting that broad suite on isolated experimental images until route checks pass. The first panel attempt disrupted unrelated battle timing, and the first government labels wrapped. Both were repaired before integration. The full time includes the new patch exporter and parent checks. A second comparable run is needed to estimate any throughput improvement.

## Reproduction

The pilot ROM SHA-256 is `dfbed6e4fcf10cf4643ee9600195522f1c7ba2ffd87bf4e9ca47313f5452011a`. The source modules compile their own edits on Azalea. The integrator checks each candidate hash and compares the combined build with the reverse order. Reuse the retained private inputs and recordings.

```sh
python3 -B -m tools.iris_stage
python3 -B -m tools.iris_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_iris_pilot tests.test_gardenia tests.test_pilot_battle tests.test_cumin_progress tests.test_azalea_stage tests.test_field_progress tests.test_expanded_patch
```

The [verification harness](../tools/iris_stage.py) checks the paired evidence, the controller runs, the expanded cartridge and the 4 MiB to 8 MiB IPS round trip. The local trial has 12 boot checks, 3,072 event lookups, 473,605 marker probes, nine save writes, 27 reloads, six player imports and 171 save-screen comparisons. Physical testing remains separate.
