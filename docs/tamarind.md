# Tamarind · Stanley and the war with Faros

[Before and after](../work/tamarind/index.html) · [Verification](../work/tamarind/verified.json)

Private 8 MiB ExHiROM on Purslane. Use the unheadered Japanese v1.1 with the IPS. Hardware checks remain deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Tamarind-ExHiROM.sfc) | 64b0a1b471a24e3c54168409898e65270e2dff35bb2c13420373d172618b61f5 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Tamarind-ExHiROM.ips) | 1e42777c39e86f151cc8528ddf473fb874c1daefa3c4d8d568f989ec5d9a705f |

## Stanley

[The 25 paired visits](../work/tamarind/64b0a1b4/stanley/index.html) include a walk from Faros and conversations on the street, at home and at the Stanley Ovation. The tests compare 66,097 samples per side and 27 panels, covering all 306 text markers. The pub still accepts input at tick 35,054. The war results, blocked business conversation and extra map discoveries use assisted flags at the checkpoint. The three map changes occur on their original ticks. Fourteen pixels of fireplace animation shift after the extra pause in 029. The returned player and quest state agree.

## Held battle trial

The first candidate 6d0d301c also changed [Broadsword](../work/tamarind/6d0d301c/battle/index.html). It passed the local cave replay, but Thomas’s longer route diverged from Purslane in B44. Work RAM differed at 56,296, gameplay differed at 58,500, and Thomas failed to reach Pidona. That version did not pass staging. The new image contains only the Stanley layer. The regression requires all 137,415 Thomas samples to match Purslane.

Run `python3 -B -m tools.tamarind_stage` to verify the retained evidence and IPS round trip. Use `python3 -B -m tools.tamarind_report` for the comparison.
