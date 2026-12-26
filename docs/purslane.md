# Purslane · Faros and the Longsword

[Gallery](../work/purslane/index.html) · [Verification](../work/purslane/verified.json)

Private 8 MiB ExHiROM on Moss. Apply the IPS to the unheadered Japanese v1.1 ROM. Hardware checks are deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Purslane-ExHiROM.sfc) | e87d14f2a46b9d6ad2942205536d3f6d484afd7f04a371816955bd6ba15cf181 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Purslane-ExHiROM.ips) | 39514cb4d7c7420a57d9241edcf8b8ace3133323688dcc0cd9140e06bab492ed |

## Faros

[Compare 41 panels](../work/purslane/e87d14f2/faros/index.html) during the ferry visit, at the pub and in the homes. Fifteen Steam records cover eleven scripts. The tests check 23 paired visits and 65,537 gameplay samples per side. Two war outcomes use assisted flags for five speakers. The company prompt retains the existing branch. The Stanley map unlock is checked. Three return frames have small animation differences after new reading pauses. The comparison identifies the exact pixels.

## Julian’s sword commands

[See all 18 lists](../work/purslane/e87d14f2/battle/index.html) or [read how the palace timing was fixed](campanula-palace.md). On Thomas’s journey, Julian’s Brusque Slice and Artful Slash keep three pixels on the left in the original five-cell panel. The cursor, cost and neighboring rows stay put. The tests compare 2,455 video frames and a 169,771-sample controller trace. The work RAM difference covers 529 samples in those lists. Of these, 475 already differed from the older Cumin image. Both shorter Thomas traces match the first 137,415 samples of the corresponding long recordings.

The earlier Lily timing issue was in the fallback for a different character’s weapon in B4A. Purslane verifies that Katarina’s third-position test matches the original palace recording, including work RAM and draw timing. The six assisted palace draws match the original internal timings. Two separate B-button probes preserve the original tiles and finish 480 master clocks later within the same scanline. The Mesen checks pin those results.

Run `python3 -B -m tools.purslane_stage` for the retained evidence and in-memory IPS round trip. Run `python3 -B -m tools.purslane_report` for the comparison.
