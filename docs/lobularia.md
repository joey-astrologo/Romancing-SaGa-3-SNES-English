# Lobularia · The castle gate and the challenge

[Gallery](../work/lobularia/index.html) · [Verification](../work/lobularia/verified.json) · [Tests](../work/lobularia/tests.log)

The two gate scenes use the Steam script. In 19 the game draws three cells before inserting the captain. The English title needs extra space, so the last draw moves the pen two tiles right. A seven-pixel inset keeps the first letter in the visible part of the fourth cell. The Japanese particle supplies a final cell for names like Sarah. The following line resets the column. Across the 15 examples the column changes for 91 samples. All other recorded fields agree with Japanese v1.1, including the random cursor, text position, party and army state.

Entry 76 keeps the native enemy selection. All 48 enemy slots have a name and comma. The two following draws supply “Lord” with five pixels before the name. The game still controls both waits in the reply.

Steam leaves 191 in Japanese. The draft in the editorial log uses all eight Steam titles, chosen by the original seven counters and the fallback for zero. The live name ends in an ellipsis. The formation remains live. A trial shared tiles with the name and formation, erasing letters on the second page. Separate tiles now keep all three rows intact.

The checks cover 8,398 samples and 99 captures in assisted Snes9x scenes. Earlier tests cover another 35,920 samples and 560 images. Final editing and campaign routes remain for Phase 7.

Run `python3 -B -m unittest tests.test_army_castle` for retained evidence and `python3 -B -m tools.lobularia` for the private pair.
