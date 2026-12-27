# Vervain · Fairy village and the eastern campaign

[Paired gallery and searchable text](../work/vervain/index.html) · [Verification](../work/vervain/verified.json) · [Progress](../work/cumin/progress.html#pace)

The comparison starts with Lunaria. The new build adds 101 distinct Steam records and 69 more story scripts. Two lines from 9FF were already translated. A separate helper holds two speeches from 9F3 and counts as storage only.

## Butterfly directions

The Japanese colors all call the same ending in 6AA. Steam gives each a complete sentence. The compiler compares each prefix plus 6AA to the corresponding Japanese record and writes the whole English sentence at the caller. The original ending remains intact. Both red hints are deliberate. One comes from the random draw and the other from the rescued fairy.

The tests use both a normal random draw and a seed of zero for red. The game selects the answer in both. The rescued fairy uses six values of the existing route flag. The tea choice recalculates the relative jump over the refusal and checks that accepting tea reaches the original sound command. The punchline picture comes from the timed pause before the window closes.

## Eastern campaign

The old 9FF selector pointed to a mixed Japanese and English scene in bank 43. Its bytes remain untouched. Only the expected five-byte selector can be replaced. The longer proposal in A02 uses a single English “you” for the singular and plural forms. Its Japanese-only second source row ends the sentence and is checked together with the first. The original B74 helper only supplies the plural suffix. Both versions of the scene reach the same flag writes. A01 uses small windows for the news of the arrest and the letter. The first trial lost the start of the news and split “Chief” across lines. Both are now checked against the actual rendered pages.

The 2,398-byte Zelnam event exceeded the largest contiguous free range of 1,864 bytes. The existing script call mechanism now runs two consecutive speeches in BF9, a previously empty event with no explicit callers in the original script archive. The three assisted party sizes check the return to the next speaker, the subsequent party requests and the final quest state. The original map and reader code are unchanged. Include this event in the natural route review.

## What the checks cover

41 paired Mesen cases verified 108 English screens, 133,851 foreground pixels, seven menu selections and 256 quest bytes per case. The comparisons use Julian’s opening as the starting map, with controlled party sizes, flags, names and entry points. Pictures can show different scenery and people than a natural visit. The scene with Julian’s name exercises the branch using his opening name. A separate sample uses Sarah’s default name. The short two-part lines keep their original delays. Longer speech can require extra player advances.

The tests stop at the next map command, script handoff or battle setup where appropriate. They cover the translated lines and choices, including selected final-battle speeches. The preceding lead-in, battle results and full routes remain outside these checks.

Run `python3 -B -m unittest tests.test_fairies` and `python3 -B -m tools.vervain` with the retained captures. The private IPS requires the original Japanese v1.1 ROM.
