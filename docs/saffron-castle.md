# Saffron · Castle Leonid

[Paired screenshots](../work/saffron/castle.html) · [Measurements](../work/saffron/castle.json) · [Castle checks](../tools/saffron_castle.py) · [Tests](../tests/test_saffron_castle.py)

This private study adds eight Steam text records across three more scripts on top of [Anise](anise.md). Records 45655 and 45708 contain only pauses and do not count toward the text total. Both layout choices include the [revised companion reader](anise-menu.md). The entrance placement remains open.

| Event | Steam | How to check |
| --- | --- | --- |
| 4D8 | 45561 | A gives 26 and 41 pixels at the borders. C gives 34 and 33. Both wait on 73019–73207. |
| 4D9 | 45591, 45617, 45640, 45655, 45658, 45670, 45708 | Check the speaker changes, all 13 settled pages, and three uses of Monika’s name. |
| 4E2 | 46106, 46119 | Return from the cave for the report on Mikhail and the return to Loanne. |

The [original study](snow-leonid.md) describes the first two events. The first English introduction doubled one confirmation. The preferred script uses the native speaker switch there. With one tap every 180 frames, Japanese and both combined layouts take 16 taps and return control at tick 76776. The slow trial starts at a saved approach. Ten assisted name trials per layout change the active character and keyboard buffer. Each checks the entire line in Bold, including punctuation. The normal replay uses Thomas renamed Luna throughout.

## After the cave

The [compiler](../tools/anise_victory.py) compares the untouched Japanese 4E2 event with the Steam text, checks each name, preserves the intervening native commands and keeps the original ending. The three calls for Mikhail, Godwin and Loanne remain live. The [reader](../asm/anise_victory.asm) runs after the welcome guard. It checks event, limit, return position and name bytes before supplying the English tiles. A failed check returns to the prior reader. This route proves the native names in 4E2. Renamed Mikhail has no demonstrated route to this speech.

The first standalone victory report changed Thomas’s route through Myules at 115609. A combined prototype reached the end but moved the two prompt times by one frame in opposite directions. The final version uses a 2B 02 hold before the native cue and a 2B 03 hold plus two 4E 01 50 skips before the second wait. This preserves the cue at 109198, the pauses on 109200–109310 and 109373–109500, and the transition to B59 at 109503. The same controller stream works from power-on to the street. No edits touch the randomization or movement code.

## Scope of the comparison

Each 137,415-frame Snes9x run checks the same buttons, map, player position, party, clock, random state and balance, plus 24 full memory samples. The control’s entire trace equals the earlier Anise trace. The English trial has different work RAM including the text and interpreter buffers. All 13 victories agree. Both trials return to Pidona with one jewel and 2,620 aurums. The last street image matches Clove byte for byte. Three pedestrian regions differ from Anise by 803 pixels. Mesen checks all 3,072 slots and 229,379 marker probes per layout.

The two SHA-256 digests are pinned in [the builder](../tools/saffron.py). The recorded controllers and checks are private. Run the following from the project root to verify the recordings and rebuild the gallery.

```sh
python3 -B -m unittest tests.test_saffron_castle tests.test_snow_leonid
python3 -B -c 'from tools.saffron_castle import gallery; gallery()'
```

The paired folder holds the revised menu control and the welcome without the victory speech. Use `saffron.record(path, image, 'base')` for each of those fresh captures. Use `saffron.capture(layout, root)` in a fresh folder for each complete English replay, including the Mesen sweeps and the slower name tests.
