# Myrtle · Army awards and custom names

[Comparison](../work/myrtle/index.html) · [Evidence](../work/myrtle/verified.json) · [Checks](../work/myrtle/tests.log) · [Renderer](../tools/army_strategy.py)

Use Myrtle or a later corrected build for army playtesting. The earlier wide transfer flag at 0409 could coincide with the low byte of the custom-name advance in the matchup and produce a black screen. Scilla reproduced this with Iiiii and WHIJKLA. The new code clears the scratch word after compositing the name and before outlining it. A shorter delay pays for the store and jump. All 74 matchup panels, including all 17 edited names, match Arnica. The 5,979 samples agree outside the five bytes of renderer scratch.

## Live rewards

The three sixteen-byte groups at EF:D53C supply the awards in 43–48. The first 13, 11 and 10 entries respectively are the primary pools. The other entries are additional awards. For 48 the script can also supply an index at 7F:7F63. The fixture covers the whole last group. This establishes display coverage for 40 combinations with 31 distinct IDs. Acquisition conditions in normal campaigns remain for later playthroughs.

The new reader keeps the Japanese script, timers, commander token, selection and learned bits. The primary pages show the live name above “develops a new strategy” and “from the battle!”. The reward occupies the middle row of the following page. The last row starts with “is”. Previously only some commanders and attack awards were covered. Every page uses the Steam words. Note the plus sign on All Guard+.

## Checks

A first trial sent the shorter formation-menu timing into awards and shifted the random cursor. All awards now use the original order timing. Direct comparison to the Japanese v1.1 cartridge covers all 13,120 samples of the assisted Snes9x fixtures, including all eight default names, two edited-name extremes and a button press in each message. The random state, party, army, script cursor and transitions agree. The third transfer in six cases briefly uses column 13 instead of 14 to draw the text. The next sample returns to the ordinary cursor.

The 146 text comparisons check the foreground, arrow and surrounding image. The earlier 44-case award replay has the same party and learned slot throughout. The earlier English overlay had alternate text addresses and a different intermediate random cursor until the pause. All 3,080 sampled CPU positions at the pause agree. The earlier matchup, formation and order replays bring the regression total to 26,574 samples. Run `python3 -B -m unittest tests.test_army_strategy` and `python3 -B -m tools.myrtle` for the checks and private pair.
