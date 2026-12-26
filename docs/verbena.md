# Verbena · private playtest

[Before and after](../work/verbena/index.html) · [Measurements](../work/verbena/verified.json) · [Overall progress](../work/cumin/progress.html)

The 8 MiB [ROM](../build/latest-build/RS3-English-Verbena-ExHiROM.sfc) has SHA-256 `613cb6295109b94597b9e955bdbdde18b4bf6309d13cb7ca70dc55864a0dc150`. Applying the [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Verbena-ExHiROM.ips) to the clean headerless Japanese v1.1 ROM reproduces it. Keep preview saves separate. Physical validation remains deferred.

## Thomas and House Claudius

[The kitchen repair](lotan.md) restores the earlier controller route. In the combined ROM all 137,415 recorded frames reproduce the isolated repair. All three pictures with matching Cumin captures are byte-identical. All 84 palace pictures match the previous translation, including four custom names.

[House Claudius](../work/verbena/trial/house/index.html) brings eleven Steam records in six scripts. Katarina can reach Thomas’s family from power-on. Six assisted visits cover introductions, the choice and the history of the succession. One shared input schedule reproduces every picture in the 3,108-frame reenactment. Other reading speeds can move the soldiers and change the duration. The captions still need translation. One sentence about Clemens is [flagged for editing](editorial.md). See the [branch notes](pidona-house.md) for the timing observations.

## Loanne and Yarmouth

[Development](../work/hibiscus/development/aligned/index.html) adds six Steam records in four scripts. All 41 possible products have English names. The 53 assisted tests cover 90,630 frames with 318 captures on each side. An artificially exhausted research list can leave the item unspecified. The original game then shows a stale name and spends 50,000 if accepted. The fallback lookup still uses Japanese in this case. Normal reachability remains unknown. The IDs, item prerequisites and money changes are untouched.

[Warbat’s two attacks](../work/verbena/trial/battle/index.html) fit in wider windows. The added area covered background in all 245 changed frames across three input sequences. A separate extended idle replay reached the same intro with matching RAM hashes from frame 54,167. One artificial invalid-length case returned a scanline later in the same frame. See the [timing details](redbud-wave.md). The right-aligned Lightspeed title still needs translation.

## Rechecking this build

```sh
python3 -B -m tools.verbena_stage
python3 -B -m tools.verbena_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_verbena tests.test_lotan tests.test_redbud_wave tests.test_pidona_house tests.test_hibiscus_development tests.test_cumin_progress
```

The combined checks retain 12 startup cases, nine writes, 27 reloads, 171 save screens and six previous save imports. There are 3,072 selector checks, 539,141 routing probes, 12,288 upper-bank boundaries, two independent 74,184-case reader recordings and a 57,360-case timing sweep. The selector guards reserve the empty fallback positions. The tests replay the previous policy, military, Help, advisor, workshop and palace captures. This is an intermediate private build with partial English coverage.
