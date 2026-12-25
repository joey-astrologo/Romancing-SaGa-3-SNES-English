# Thomas’s home in Pidona

[Before and after](../work/pidona-home/speaker/index.html) · [Measurements](../work/pidona-home/speaker/results.json) · [Builder](../tools/pidona_home.py) · [Name and speaker routines](../asm/pidona_home.asm)

The private study `0b84670ea0e082ff60bdd1e3a48ed9fb2f486c38cb22b6a38cf6c6846672a2c0` applies to the [Sorrel experiment](sorrel.md). It keeps Steam lines 65659, 65686 and 65700. Line 65659 contains two pauses. Katarina reaches line 65700 on the regular controller route. The alternative uses a temporary change to the Thomas flag immediately before the second press. The [Japanese audit](../work/sorrel/audit/index.html) records both matches.

## Two routes through the same entrance

Thomas bypasses the speech in the opening replay. Moving all of event 532 to bank 53 moved later animation frames even though the entrance looked correct. The final experiment leaves its directory entry, flag check and first actions intact. FB:68E2 switches banks at the speaker only. The guard checks the bank, cursor, limit, event and depth. Event 533 gets its own bank 53 entry. There are 50 new marked text blocks. The English plural uses “you” and avoids the Japanese suffix helper B74. Both references to his title on a visit keep the original NPC name operation.

The prefix uses the same five-pixel gap and Bold shapes as Thomas’s Pidona welcome. The short-name case needs a second call to fit the end of “Master” beside the name. One attempt overlapped the first two bytes of the old mask and left one stray white pixel. We protect the entire older block and compare every white pixel in each window. The default and typed Thomas images agree, except for the 20 pixels of the blinking arrow on the absence page.

## Evidence

- The Snes9x runs cover 19 paired visits and 54 windows. Two recordings start at power-on. The rest use a shared checkpoint. The assisted tests include a party of one, a renamed Katarina, a silent entrance and seven spellings in both branches. All three ordinary button presses work in each speaking case.
- An early prefix check shortened a branch and changed a later forest encounter. Isolated replays separated prefix placement, punctuation and the default name. The corrected routine keeps the original taken branch. All 137,415 Thomas field samples, 68 pictures and recorded memory snapshots match the control.
- The controller and quest comparisons cover the next four routes, including a purchase, declining the purchase and missing the hint. All 46 later pictures and progress logs match. Text and interpreter bytes differ in work RAM. Each route has its own recorded hash. The verifier checks party, inputs, positions, activity, quest flags, jewel and money independently.
- Mesen checks all 3,072 selectors and 229,379 marker samples. The speaker probe covers 1,904 cases. The three name probes check 9,225 earlier outcomes with identical timing, 15 new matches and 54 rejected inputs. Rejected inputs must preserve registers and continuation.

Run `python3 -B -m tools.pidona_home_check` to verify the saved evidence and generate the page. Use `--record` only with fresh recording destinations. Run `python3 -B -m unittest tests.test_pidona_home` for the automated checks.
