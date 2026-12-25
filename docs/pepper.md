# Pepper · Julian visits Ellen

[Compare the two builds](../work/pepper/paired/index.html) · [Measurements](../work/pepper/paired/results.json) · [Overall progress](../work/cumin/progress.html)

The private emulator trial builds on [Carob](carob.md). Its SHA-256 is `5bbdcfd5274a5bb23da32b49586eb56dc265726d9857311628d14ad6be2e3251`. Keep Chervil and Juniper Events available for play while the inherited Sorrel layouts remain provisional.

## Steam records

| Event | Steam lines | New address |
| --- | --- | --- |
| 478 | 49558, 49563, 49576, 49582, 49584, 49591, 49597, 49601, 49609 | 53:E710 |
| 479 | 49626 | 53:E91E |
| 47A | 49639 | 53:E991 |

The original Japanese bytes match all 11 records. Steam’s English uses character slots FA and FB for the invitation and the Princess Guard. Its two records with no visible text add nothing to the total. The first decision retains both destinations. The second keeps the invitation, exit, party update and subsequent event calls. The second response uses the same name test and live template as Sarah’s question, with a period after the player’s name.

## Expanded marker table

The original marker table stopped before a potential reference at 67:AB60. To leave that area alone, the new build changes only the address operand of the indexed load at 67:A21C. It now reads the table at 69:9800. The first 1,376 bytes are identical to Carob and the original copy is intact. The remaining table is zeroed except for the marks on the new lines. The new ranges match the source mirror before insertion and the build checks for event overlap and direct long references. The emulator comparison checks all 3,072 event lookups and the entire bank 53 marker probe, including all 146 additions.

## Assisted comparisons

The two menu selections are independent. The tests cover every combination of the two answers, two invitation outcomes, three travel plans and two reading intervals. The branch with the edited name has extra cases for one to eight letters. Both builds use identical button presses within each pair. The second answer has one fewer page, so its input sequence skips the corresponding advance on both builds.

All 72 pairs agreed over 159,318 frames per cartridge, including the party state, map, position, random cursor and return to control. There were 1,536 screenshots and 1,128 Bold windows checked. Selected rows use pulsing red ink. The default and typed Julian pictures agree. A further 18 Sarah visits matched the Carob screenshots, field logs and party snapshots byte for byte.

These tests use temporary settings at the Loanne table. A visit from power-on as Julian is still needed. The separate eight-opening ledger remains unchanged.

Run `python3 -B -m unittest tests.test_pepper tests.test_carob tests.test_cumin_travel tests.test_cumin_progress tests.test_mint_commands` for the saved comparisons. For fresh runs, give a new directory to `tools.pepper_run.record` and then `tools.pepper_run.sarah`. The report generator reads the paired directory.
