# The special room at Pidona

[Original and English recordings](../work/pidona-inn/rooms/paired/index.html) · [Controller checks](../tools/pidona_rooms.py) · [Digit reader](../asm/pidona_rooms.asm) · [Regression tests](../tests/test_pidona_rooms.py)

## Where the dialogue comes from

The original special inn events are 86C at FC:396D and 87E at FC:411D. Steam lines 40257, 40275, 40277, 40279 and 40928 match both scripts, including the guest count, the price and three response choices. The source check rebuilds the Japanese message bytes, recognizes both number commands and checks the text of all five English records. The first greeting carries a pause. The SFC selection wait serves as the second stop after the price.

The Pidona room overlay occupies 53:3000–3188, with 55 glyph markers. The reader at 5D:E600 uses the existing bank and depth checks, the event ID, its limit and the two return addresses. It takes a live digit from the number buffer and draws the digit together with the neighboring edge of the word in one 16-pixel block. There is a price table, a separate guest table and spare masks for additional digits. The tested offer uses one digit per value. Steam puts the price first. The original game puts the guests first. The test setting the price to six and the count to four distinguishes the two values. B closes this test without purchasing anything.

## Paired tests

The normal two-person visit starts at power-on. The other eight tests resume from the approach to the same counter. The ordinary low-WP test keeps both quest flags intact. The remaining seven set the two flags separately for one interpreter step each and restore them before the greeting. With one WP, staying restores 26 WP and charges two aurums. A healthy party keeps its money. The special free stay restores WP, keeps the money and moves to map 305. The counter still rejects a party with one aurum before showing any choice.

The greeting reaches its wait seven frames later, the choices six frames earlier and the invitation four frames earlier. The low-funds branch enters 884 eight frames earlier. Each original button press works. Control returns at 29,229 for cancellation or refusal, 29,849 for a normal stay and 29,991 for the free stay. At those final positions the controller traces, party and quest bytes and matching screen captures agree. The tests compare all white and red lettering pixels in the special offer, including the selected row and the live numbers.

## Following the jewel

[Clues](pidona-clue.md) · [Full route checks](../tools/pidona_stay.py) · [Upstairs](../work/nutmeg/trial/through/edit/t35900.png)

A longer test starts from the servant in the house. It supplies only Thomas’s prerequisite on Katarina’s route. Ordinary button presses earn the clues, spend 500 aurums and choose the free stay. The observed byte at 7E:F4C5 progresses from 00 to 40, 41, 42 and 43 as the servant, man in pink, shopkeeper and innkeeper respond. The upper nibble holds the first clue and the lower nibble reaches stage three. The two earlier flag substitutions at the counter are absent here. Both recordings release control at 35,571 with 1,600 aurums. This is distinct from the isolated inn test where the starting flag is restored to zero and advances to one.
