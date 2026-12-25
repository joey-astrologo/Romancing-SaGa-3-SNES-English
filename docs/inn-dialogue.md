# Traveling Myules · the inn counter

[Room and refusal comparison](../work/myules-inn/dialogue/paired/index.html) · [Number alignment](../work/myules-inn/dialogue/spacing.html) · [Builder](../tools/inn_dialogue.py) · [Controller route](../tools/myules_inn.py) · [Tests](../tests/test_inn_dialogue.py)

The player can enter the inn east of the pub in Myules. The SFC runs event 867, asks 881 for the room data and calls 882. The latter normally uses the same low-funds reply as [Pidona](pidona-funds.md). Steam distinguishes the contexts. The short experiment showed the ferry line at the inn, too.

The follow-up translates 882 using Steam 41002, 41022, 41024 and 41080. The source records order their numeric placeholders differently between languages. Keep the SFC instructions for live guest count and price under the corresponding English labels. The new refusal uses the original A9 test for male and female replies. On failure the script finishes with the same 43 command as 884. The ticket office still uses 884. Special inn 86C remains to check.

The first draft put the refusal after 27 2A 2A. The room selection then fell through into the refusal. Both retained trials put the selection at the end of the script and skip the refusal when the balance passes. The rejected draft and the failed number format probe stay outside the build.

## Evidence and limits

Both images use 53:2280–23FF and 54:0450–047F within checked mirrors. Mesen confirms 3,072 selectors and 229,379 marker tests per layout, including 2,540 bank 53 markers and 391 bank 55 markers.

| Layout | Guest count | Price | SHA-256 prefix |
| --- | --- | --- | --- |
| A | x147 | x175 | `cefb5d4e` |
| B | x175 | x175 | `2df12721` |

Both retain the live digit shapes and room choices. B adds two empty cells before the guest count. The approved layout B is the default and appears in [Sequoia](sequoia.md). Each version has 24,135 sampled frames across six recordings. Only the first run starts from power on. The one-aurum, zero-aurum and male cases change the balance or speaker after a checkpoint. Leave and B use normal input after that checkpoint.

Katarina with full health gets the quote of one aurum and has the same money after staying. Zero aurums triggers refusal even at full health. Both characters in the refusal tests are represented on screen by Katarina. The assisted actor nibble is restored at 19,950. The return occurs at frame 20,059 for a refusal, Leave or B and 20,679 after sleeping. Two wall torches differ by 44 pixels in the refusal exit. The affected regions are byte-identical to the original flame shapes captured at 19,728. Other pixels agree. The interpreter reads numbers at different times and remains in 882 for the new refusal. The scene, party and flag digest, RNG and input schedule agree.

The [two-person follow-up](../work/myules-inn/party/index.html) adds 27,398 frames per image over five cases. [The tests](../tests/test_inn_party.py) compare each digit with the Japanese number cells and pin the party data at the counter, quote and return. An assisted 24-aurum quote separates the values. Restoring spent WP used two aurums. Lowering HP alone used none. A short wallet returns control at 22,769. Both torch regions match the control captured 15 frames earlier. Recheck other inns before generalizing. The [menu archive study](event-menu-context.md) lists 18 callers. Recheck using `python3 -B -m unittest discover -s tests -p test_inn_dialogue.py`. Generate the gallery with `python3 -B -c 'from tools import inn_dialogue as t; t.write()'`.
