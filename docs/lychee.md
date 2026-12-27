# Lychee · The defense of Loanne and merchant rewards

[35 screen pairs](../work/lychee/index.html#scenes) · [Evidence and hashes](../work/lychee/verified.json) · [Campaign tests](../work/lychee/tests.log) · [Shared regressions](../work/lychee/regression2.log)

Use the private 8 MiB image or patch unheadered Japanese v1.1. Rebuild with `python3 -B -m tools.lychee`. The capture helper is `tools.campaign.capture` for Papaya and Lychee.

## Campaign and merchant checks

The 28 new Steam records cover 20 field scripts. Compare the original Japanese against Steam before replacing the text, preserve control flow and check the encoded rows and branches after placement. The 25 assisted Mesen pairs check 51 screens including two empty exits, 77,566 text pixels and 13 selections. Compare calls, flags and account changes in the opening room. Wait until Phase 7 to check the actual campaign battles, map transitions, treasury display and the routes into these business quest endings.

| Events | Coverage |
| --- | --- |
| AAC → AB1, AB4, AB9, ABC, ABE, AC1, AC3, AC5, AC8 | Nine reports through Orders and Sitrep, plus the Standby exit |
| AB3, AB6, AB8, ABB, AC0 | Rally, three officer choices with both delays, reinforcements, withdrawal and the pause before the Loanne transfer |
| ABD, AC9, ACA | Treaty success and failure, western victory, defeat and the direct fallback |
| ADD, ADE, ADF | Two Abyss League outcomes and the contraband reward. Compare 336 bytes for each of these and both treaty results |

## Additional field storage

The previous largest free span was 488 bytes. Eight extra regions add 147,128 usable bytes within the 8 MiB image. After placing 4,165 bytes of script data, alignment, separators and short fragments leave 158,632 bytes free. The largest remaining span is 2,584 bytes.

The reader checks all 3,072 event selectors and 398,856 dispatch cases with Papaya, synthetic markers and the finished image. Fallthroughs for previously unmatched even banks take an extra test. Earlier successful routes, odd banks and bank 42 retain their measured timing within the memory refresh allowance. The 145 Help entries still pass the paging check. Julian’s tower confrontation and the Minstrel’s recent song retain identical event traces including frame numbers. All 32 screens retain their text pixels. Background pixels differ on tower pages 9 and 13 and the song’s fourth page. Revisit the effects in their original locations in Phase 7.
