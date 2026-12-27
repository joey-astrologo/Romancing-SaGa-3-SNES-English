# Mullein · Moses and Deadman’s Well

[72 before and after comparisons](../work/mullein/index.html) · [Cartridge checks](../work/mullein/verified.json) · [Tests](../work/mullein/tests.log) · [Project pace](../work/cumin/progress.html#pace)

## What changed

Undine and Volcano recruit the party, offer advances, respond to a challenge and pay rewards. Both can discuss Vanguard. The students have a separate reply. The town rumor changes tense, the well guards take orders, and the two rivals argue over the shield.

The 22 SFC scripts use 58 distinct Steam records. The five Vanguard questions have identical output for each of the eight heroes. Two shared events contain the four male and four female versions. Counting each caller’s source ID once gives 58. Counting the stored renderings, including protagonist variants, gives 98. The six additional storage events 7A0–7A5 add no story coverage.

The SFC and Steam differ on the final particle of Monika’s question, a stop in Undine’s order to the guard, the stop after the Volcano challenge and the honorific in Volcano’s apology. The source checks admit these specific differences. The [editing list](editorial.md) records English concerns.

## Evidence and scope

The compiler checks the native script spans, inspects the Japanese speech helpers for each protagonist, and preserves the original menu order, movement commands, transfers and payment bytes. Readback verifies both marker maps, all 124 English pages, the voice skips and both tense branches. Mesen provided 26 paired cases with 13 choices and 97 checked English screens. The pixel comparison covers 116,996 foreground pixels. It excludes the white costume at the top of the test room in the northern mansion captures, outside the expected text.

| Starting at 100 aurums | Begonia | Mullein |
|---|---:|---:|
| Accept either advance | 2,100 | 2,100 |
| Decline or challenge | 100 | 100 |
| Undine’s reward | 5,100 | 5,100 |
| Volcano’s reward | 6,100 | 6,100 |

The assisted fixture starts at Julian’s first line. It skips local transfers 1001 and 1003 and validates the bytes for battles 21, 25 and 28 before resuming at the victory continuations. These skips exist solely in the test script. The two duel cases stop at battle 20 or 24. The well cases stop at the final transfer. Check the normal trigger, original room and actor positions, combat returns and the scene after leaving in Phase 7. The separate gate pass in 663 remains to be matched.

Rebuild and recheck with `python3 -B -m tools.mullein`. Run `python3 -B -m unittest tests.test_moses` for the paired tests and the negative voice and tense checks.
