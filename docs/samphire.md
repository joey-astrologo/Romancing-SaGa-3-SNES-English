# Samphire · Vanguard and Harman

[Before and after](../work/samphire/index.html) · [Evidence](../work/samphire/verified.json) · [Progress](../work/cumin/progress.html#pace)

The eight newly translated events contain 37 distinct Steam records. The gallery shows all 108 versions after expanding 10 sets of eight protagonist replies and one pair of alternatives. The progress ledger counts a record once, even when eight people have different lines.

## Speech and storage

[The speech reader](../tools/field_voices.py) follows the original role flag A9, Japanese suffix calls, conditional branches and returns. It rejects unrelated opcodes in speech helpers. Steam lists Monika before Katarina. The SFC uses 6 for Katarina and 7 for Monika. Speaker tags bind the English to the corresponding SFC role. Two small Japanese differences for Khalid are documented in the [editing list](editorial.md). The original Japanese-only helpers remain in place for other callers.

The new lines use the existing Bold renderer, native A9 range tests and measured jumps. The verifier reads the branch bounds, checks the destination of each skip and requires exactly one response for each role. The longest three speeches use empty event slots BF6–BF8. The build checks the original archive for explicit references, checks the selectors and uses the normal call stack. The hands-on tests cover calls from both negotiations, including the full-party path. Keep the helper numbers reserved.

## Payment and recruitment

| Captain’s choice | Offer values written | Final wallet |
|---|---|---|
| Volunteer | 0 | 100 |
| Take the first offer | 0, 3,000 | 3,100 |
| Ask for more | 0, 3,000, 5,000 | 5,100 |
| Return with the negotiation flag set | 5,000 | 5,100 |

Mesen started with 100 aurums. The paired checks compare every offer, the final three-byte amount at EF01, the wallet at F31A and 256 quest bytes. The repeat state uses the original B8 flag set to F. All eight roles tested the counteroffer, repeat negotiation and question about the dolphin. Harman’s request stays visible while the player chooses. The full-party branch clears his window before the existing rejection. The agreement path continues through the party update and the next event.

## Mahzoz directions

The direct conversation in 5E3 originally passed a wide window test. Entering through 5E1 after the control-room diagram left a smaller window and dropped the beginning of the directions. The English now uses two pages with a break after “market for,” on either route. The script still occupies 357 bytes and keeps the same selector. Both frames on both routes are checked.

## Limits

The 34 paired fixtures set the initial event, speaker, party size and quest flags on Julian’s opening map. They compare 32 actual choices and 284,882 foreground pixels in 201 English captures. All versions pass cartridge readback. Natural visits, timing review, the launch and longer routes remain open. Run `python3 -B -m unittest tests.test_captain` and `python3 -B -m tools.samphire` with the retained captures.
