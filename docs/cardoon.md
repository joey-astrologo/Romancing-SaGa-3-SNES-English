# Cardoon · Broadsword in Godwin’s cave

[Gallery](../work/cardoon/index.html) · [Evidence](../work/cardoon/verified.json)

Private 8 MiB ExHiROM on Gentian. Use an unheadered Japanese v1.1 ROM with the IPS. Hardware testing remains deferred. This weapon label does not change field coverage.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Cardoon-ExHiROM.sfc) | fa1a9ffcfed241d03a119cb3fa881a6ac21a73c0617f3726f5e7622787a45cb8 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Cardoon-ExHiROM.ips) | 0609322abaf6911ed3fd3ee8eeb7c018d18c66b59cbbaa443b07993c1b19f9e7 |

## Broadsword

[The cave comparison](../work/cardoon/fa1a9ffc/battle/index.html) covers Julian’s first list, quick switches, cancellation and attack. Of 1,643 frame pairs, 461 change only inside the weapon lettering. The other list entries still use the existing renderer. The unarmed list is incomplete.

The rejected [Tamarind trial](tamarind.md) changed the timing for a seven-cell bow. The new dispatch handles the old entries first. Six dedicated requests agree at each measured instruction. The Broadsword transfer returns six master clocks later at one probe and two earlier at the next. Thomas’s 137,415 frames, RAM samples and screenshots match Purslane. A second recording from a checkpoint at 103,162 adds overlapping coverage through frame 169,770 with another 60 matching pictures. The tests check all seven extra requests in addition to 159 Mesen cases.

The [Bergamot experiment](bergamot.md) restored the bow timing, but a four-clock difference persisted during Julian’s attack. Cardoon changes the delay on the Broadsword branch alone. The usual CPU sample differences now end at 145,774.

Use `python3 -B -m tools.cardoon_stage` to verify the retained replays and IPS. Use `python3 -B -m tools.cardoon_report` to rebuild the summary.
