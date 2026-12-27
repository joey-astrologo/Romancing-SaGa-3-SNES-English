# Marula · Show of Wonders, Dolphin Figurine and mountain camp

[27 screen pairs](../work/marula/index.html#scenes) · [Evidence and hashes](../work/marula/verified.json) · [Regression tests](../work/marula/tests.log)

Use the private 8 MiB ROM or apply the IPS to unheadered Japanese v1.1. Rebuild with `python3 -B -m tools.marula`. The capture helper is `tools.wonders.capture` for Acorn and Marula.

## The show

The poster keeps all four Steam lines. The crier uses three manual pages. The ticket booth asks for 10 aurums. The five automatic delays in the fairy scene still use 32 units each. Both tents return to the existing 8F4 audience and farewell. The 884 refusal elsewhere ends with 43. The new 8F5 copy has the same English blocks and leaves the original implicit return in place.

| Event | Records | Test |
| --- | --- | --- |
| 8ED–8EF | 18247, 18263, 18286 | Poster, invitation and warning |
| 8F0, 8F5 | 18296, 18308, 18310, 18441 | Pay from 250 or 10, decline, arrive with 9, return with a paid ticket |
| 8F1–8F2 | 18331, 18339, 18352, 18357, 18363, 18368, 18378, 18385, 18388 | Both performances, six new audience lines and the existing shared ending |
| 8F7, 903 | 18450, 18698 | Two short reactions |
| 685–686 | 38816, 38848, 38850, 38876, 38907 | Cave exit, success and full inventory |
| 6C9 | 74407 | First visit and repeat visit, both choices from the existing 6CB menu |

The ledger counts 20 new records and ten additional scripts. Acorn already includes 18331, 18339, 18378 and 18441. The Japanese butterfly suffix in 6AA is folded into its seven callers by the earlier [fairy compiler](../tools/fairies.py).

## Checks and limits

The 20 paired Mesen cases compare the original and new paths from the opening room. The tests skip map commands 11D3, 1000 and 1001 for the crier and the two tents. The exit and return-to-base cases stop before the destination commands. The other cases run through the event return.

All 24 records appear in the 39 checked English screens. The offline checks cover all 32 variants. The test compares 336 bytes of wallet and inventory data before and after each of seven cases. Payment sets AD to F exactly once. Both tests with ten or more aurums and an accepted purchase lose ten. The other three ticket cases preserve the wallet.

The treasure script sets item D7 before the grant. The English receipt uses that item's verified Steam name. The full inventory branch ends before the successful pickup sound and movement. Only success puts D7 and a count of one in the first open slot and advances 9D from four to five. The party flag check before the encounter and the battle call are unchanged. Verify the actual battle, movement through the tents, staging of the audience, and the two map transfers in Phase 7.
