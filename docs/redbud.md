# Redbud · private playtest

[Paired screenshots](../work/redbud/index.html) · [Measurements](../work/redbud/verified.json) · [Progress](../work/cumin/progress.html)

The 8 MiB [ROM](../build/latest-build/RS3-English-Redbud-ExHiROM.sfc) has SHA-256 `27adfedeb9eee76e651d4f5af7762e00f39e1125faea7ad51a0fad7a2f9f24c0`. Applying the [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Redbud-ExHiROM.ips) to the clean headerless Japanese v1.1 ROM reproduces it. Use a separate save for this preview. Hardware checks remain deferred.

## What changed

* [Domestic and Diplomacy](../work/hibiscus/policy/aligned/index.html) add 32 active Steam records in ten scripts. The 74 assisted visits vary funding, treaties and availability. Ten extra presses test the first accepted frame. The full Domestic list takes six more frames to finish drawing. A single B press during those six frames works only in Japanese. Holding B for ten frames cancels both. All donation lists open on their original frames. The [price discrepancy](editorial.md) remains unchanged.
* [Military](../work/hibiscus/military/final/index.html) adds 22 active records across 18 scripts including shared code. The 24 assisted replays cover the three proposals, all thirteen awards and failed payments. All proposals still cost 50,000. The three rejection tests force the balance to 49,999 after the offer. Steam command 42 and disabled event 54385 support the SFC award Info Leak L5. That event is excluded from the 832 active records.
* [The Yarmouth battle](../work/redbud/27adfede/battle/index.html) now names Souffle, Robin and Warbat in four positions. Mesen checked six matching draws and 23 controls. Of 8,005 frame pairs across three input sequences, the 1,478 differences were confined to the name panels. A separate replay through frame 63,349 confirms the same defeat and intro with matching RAM digests from 54,167. Poison Fangs, Ultrasonic Wave and Lightspeed remain in Japanese.

The 293 field scripts have at least some English or participate in translated messages. The figure includes shared endings. It does not measure complete scenes or player visits. The last full opening audit remains Cumin. A later Thomas replay diverged on Rosehip and is under investigation separately.

## Reproduction

Run from the project root with the retained private inputs and evidence. The recorder functions in tools.redbud create new folders. Verification reads existing captures.

```sh
python3 -B -m tools.redbud_stage
python3 -B -m tools.redbud_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_redbud tests.test_pansy tests.test_hibiscus_policy tests.test_hibiscus_military tests.test_quince tests.test_cumin_progress
```

The combined build replays both new menu layers against the isolated paired results. It also repeats 35 advisor and Help visits, ten palace pairs and twelve workshop checks. The save suite covers 12 boots on three cores, nine writes, 27 reloads, 171 screens and six imports. The routing tests verify all 3,072 selectors, 539,141 probes, 12,288 high-bank boundaries and 74,184 reader checks including all 65,536 positions in bank 4D.
