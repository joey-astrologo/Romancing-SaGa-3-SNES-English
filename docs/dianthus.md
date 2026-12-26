# Dianthus · Forest, dream and palace

[Before and after](../work/dianthus/index.html) · [Verification](../work/dianthus/verified.json)

Private 8 MiB ExHiROM on Periwinkle. The IPS takes an unheadered Japanese v1.1 source. Hardware checks remain deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Dianthus-ExHiROM.sfc) | 7e842e8f8606174c76faf6c104c8446b4b73176702acfa4be29897549636531d |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Dianthus-ExHiROM.ips) | a962da74dcf3230ad50fe0e1f3c0f3ca01cf770037a2b32204c2e99949fbc782 |

## Julian and Monika

[Forest and cave](larkspur-forest.md) adds five active records. The script directory now points to bank 75 for 49F. All three previously translated lines and their pauses remain. The original bank 44 copy and 21 existing marks are intact. Julian’s five name paths and Monika’s three assisted variants cover 32,575 samples and 96 captures. The cave arrow appears three ticks later. The quest flag and field return agree. The original shout and Monika’s 4A0 follow-up still need work.

## Muse

[The dream and the invitation](../work/dianthus/7e842e8f/muse/index.html) cover 11 records. The original room transition, story flags and voice settings are set up at the saved doorway, so the 15 pairs test the conversations separately from a full playthrough. All 129 panels match the expected English in both display modes. One protagonist stays on screen during the eight voice checks. A sixth party member still prevents the recruitment prompt.

## Enemy labels

[Brunnera](brunnera.md) covers 35 appearances in the [combined image](../work/dianthus/7e842e8f/battle/index.html). Each 137,415-sample Thomas control is identical to the opening of its own 169,771-sample battle replay. The additional 600 whole-memory differences are confined to the 25 red Goblin displays, each lasting 24 frames. The two captures agree on every other field. All 225 early CPU checks match. Inside the palace, 12 of 99 CPU samples differ during drawing. Six assisted requests outside the observed formations return one scanline later with unchanged graphics.

Check with `python3 -B -m tools.dianthus_stage`. Regenerate the report with `python3 -B -m tools.dianthus_report`.
