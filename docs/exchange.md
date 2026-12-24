# Julian and Thomas in the Sinon tavern

[Compare the screens](../work/exchange.html) · [Play the pilot](playtest.md) · [Full event map](tavern.md)

This page describes the exchange reference. The [playable build](kitchen.md) also translates Thomas’s invitation and the moving window.

The [compiler](../tools/exchange.py) takes the six alternatives from Steam line 59720 and Thomas’s reply from 59783. All routes except Thomas’s use “Tom”. Thomas’s route reads his chosen name. The game always looks up Ellen, using the player’s name when she is the protagonist. The question uses three rows so either name can occupy a full row with punctuation. The Japanese keyboard remains in place.

| Position | Default text | Width in Bold including outline |
|---|---|---|
| Lower window, first row | Tom, or Thomas, | 26 or 44 px |
| Second row | ya mind if I talk to | 100 px |
| Third row | Ellen? | 32 px |
| Upper window | By all means. | 70 px |

Each row has 144 pixels. The eight-character tests use the original Japanese name followed by extra letters. That checks that sharing a prefix with the default name does not trigger the English substitution. Eight Japanese letters advance 112 pixels. The punctuation uses the next visible block. Drawing one additional blank after the question mark would scroll away the top row. The short skip `4E 01 50` spends that frame without drawing the blank.

## Event and renderer

The copy of event `84A` occupies `FC:E400–E705` inclusive. Its first two speeches match the [arrival build](arrival.md). The stock Thomas test and first skip remain intact. The second skip selects the nickname, and the named path branches over it. The two paths meet at `FC:E533`. Ellen’s lookup moves to the final row to follow English word order. The pauses are at `FC:E55E` and `FC:E585`. The original script from the reply pause through both transfers remains intact.

The [renderer](../asm/room.asm) uses the first saved return slot at `$D51D` in this event. It checks the bank, event, resume address, length and bytes before drawing a default name. The two returns are `FC:E527` and `FC:E559`. The four Thomas blocks and three Ellen blocks include their punctuation and occupy `FC:EB80–ED3F`. Custom names use the original glyphs with a separate punctuation block. Sarah’s opening uses the second return slot as before.

Bold gains B and E after the previous 40 glyphs. The 631-byte renderer starts at `FA:5B10` and ends before the directory at `FA:5E20`. The image stays at 4 MiB with checksum `C654`.

## Repeat the checks

Use a passing [arrival run](arrival.md#repeat-the-checks) as the reference. The directory must still contain the individual replays.

```sh
python3 -m unittest discover -s tests -v
python3 -m tools.exchange_check "<passing arrival directory>" --jobs 8
```

The [suite](../tools/exchange_check.py) compares 41 cases with the arrival run and adds two pairs for Thomas and Ellen with their names accepted unchanged. Mesen checks 74 tavern captures across the six main routes and 22 more for the default names on the new build. It checks dispatches, name sources, mask reads, return addresses and tile patterns. The lower window must remain byte-identical under Thomas’s reply. Sarah and Thomas continue to `84B` and the other four routes reach `84C`.

bsnes, bsnes2014 Accuracy and Snes9x replay Julian before and after the change. The tests compare the lettering and window outlines at frames 5300, 5442, 5550 and 5610. Accuracy and Snes9x also check the event, bounds, script cursor and name buffer. Save tests run nine writes and 27 fresh loads across Japanese Rev 1 and the two English builds after Katarina’s choice. Two CPU sweeps exercise all 3,072 event IDs on the playable and synthetic directories. Hardware testing remains open.
