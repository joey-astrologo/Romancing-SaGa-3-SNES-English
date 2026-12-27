# Pecan · Loanne, Myules, Castle Leonid and Pidona

[17 screen pairs](../work/pecan/index.html#scenes) · [Evidence and hashes](../work/pecan/verified.json) · [Regression tests](../work/pecan/tests.log)

Use the private 8 MiB image or apply the IPS to unheadered Japanese v1.1. Reproduce with `python3 -B -m tools.pecan` and the stored screenshots. For new captures use `tools.court.capture` for Oak and the candidate for each route.

## Coverage

| Script | Steam records | Check |
| --- | --- | --- |
| 419, 421 | 50952, 50974, 51157 | Mikhail confronts the party. Monika’s separate visit uses her live name, including eight W’s. |
| 458, 476 | 48698, 49541 | The palace guard’s two forms of address and a short greeting. The guard normally requires Monika’s lead flag. The male address uses a forced combination. |
| 4D5 | 58387 | Advice in Myules before the existing 0F00 continuation. |
| 4D7, 4E8 | 45501, 45514, 46296 | The castle door test and the Holy Grail. The Japanese BE1 and BE2 grammar helpers map to Steam’s two variants. |
| 50A, 583 | 64356, 52963 | Nora leaves after the refusal. The sealed door asks for the ring. |

The 13 paired Mesen cases use the opening room. All 13 versions appear in 22 checked English screens with 16,439 matching pixels. The [earlier Nora comparison](pidona-workshop.md#independent-50a-timing-study) measured 229 fully visible frames for the longer hold. Pecan uses that setting. The first timer runs for 227 frames between the timer and close instructions. The second still takes 67 frames. Both quest bytes match Oak.

The [Loanne gate and duty scripts](parsley-dialogue.md) and [palace bedroom](hibiscus.md) already have English through changes inside the original scripts. The earlier reachability check in `tools.cumin_sisters_check.dormant` shows the original 48E returns before the invitation. Leave 48F and the unused tail alone. They earn no coverage credit.

Check real entrances, dialogue timing, dismissal, item transfers and the workshop departure during Phase 7. Several tests stop at the first instruction of the handoff. No test changes the playable ROM.
