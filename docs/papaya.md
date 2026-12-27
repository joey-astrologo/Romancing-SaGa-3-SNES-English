# Papaya · Maximus’s tower

[32 comparisons](../work/papaya/index.html#scenes) · [Evidence and hashes](../work/papaya/verified.json) · [Tower tests](../work/papaya/tests.log) · [Shared tests](../work/papaya/regression.log)

Use the private 8 MiB ROM or apply the IPS to unheadered Japanese v1.1. Rebuild with `python3 -B -m tools.papaya`. The capture helper is `tools.maximus.capture` for Guava and Papaya.

| Event | Steam records | Checks |
| --- | --- | --- |
| 057 | 74865, 74875, 74902, 38181, 74923, 74940, 74999, 75040, 75050, 75061, 75077, 75081, 75135 | All sixteen pages with each of eight voices, including the judgment line already in Guava |
| 05C, 05D | 75344, 75388, 75390, 75436 | Hold, decline, arrive alone, second switch, saved IDs and party size |
| 05F–062 | 75617, 75645, 75651, 75683, 75688 | 42 companion names × eight leaders checked offline, 13 paired callouts in Mesen |
| 068 | 75804 | Both versions of the retreat question |
| 06A | 75843, 75883, 75888 | Threat, announcement, scrolling list, item grants and full inventory |

The 26 records add 25 new ones across eight additional scripts. The pause at 75380 stays behind the party-size check. It carries no words. The exclamation at 75617 shares each rendered name. The helpers in 963–96B were empty with no direct callers in the archive. They receive no extra coverage credit. The map transition, boss fight, party restoration and five grants stay in the main events.

## Checks and limits

29 paired assisted Mesen cases cover 165 English screens. They compare text pixels, quest state, event calls, menu inputs and pauses. The checks compare 336 account bytes wherever a roster or item fixture is active. With space available, all five items reach inventory. When all 32 slots are occupied, the existing Triones Blade stack increases by one. Four other items enter storage.

The temporary flag B0 saturates at 15. The new name lookup uses the original pointer to F080 to distinguish later slots. The bubble opens after selection. For Sherbert, the opening shifts by 46 frames and the next script command by 37. For slot 41, the shifts are 62 and 51 frames. Check the timing during an actual fall in Phase 7. The 336 offline pairs include combinations that may never occur in regular play.

The fixture uses the opening room. It skips the transfer and entrance animation in 057, enters 05F just before the companion lookup and takes the victory path in 06A without fighting. Play through the real tower, check actual positions, falling party members, battle returns and the post-reward transition in Phase 7.
