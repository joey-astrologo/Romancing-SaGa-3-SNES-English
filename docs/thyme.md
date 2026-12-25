# Thyme verification

[Before and after](../work/thyme/aligned/index.html) · [Measurements](../work/thyme/aligned/results.json) · [Story tracker](../work/story-map/thyme/index.html) · [Hardware checklist](hardware-thyme.md)

Thyme is a private 8 MiB ExHiROM trial. The corrected SHA-256 is `e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610`. The earlier `403d830c` trial changed forest timing and stays in the diagnostic folder. [Juniper Events](preview-juniper-events.md) remains the standard 4 MiB ROM and IPS.

## Cooking with Thomas

The [kitchen compiler](../tools/thyme_kitchen.py) checks the Japanese text and Steam records 59928, 59978, 59993, 60008 and 60021 against the supplied files. Two Japanese fragments in 59975 and 59977 have empty English fields. The Steam family reply already covers them. The compiler keeps nine English pages and all five records in order. The Japanese scene has seven pauses. The original event bytes remain at FC1B63 through FC1C66.

Event 84B runs from 53:8400 to its boundary at 53:86ED. The [reader](../asm/thyme_kitchen.asm) handles the 136 new text markers, Thomas’s name with the comma and Julian’s name followed by the possessive ending. Sarah uses Steam’s nickname Tom. The [comparison](../work/thyme/aligned/kitchen/index.html) shows each pause and the windows that remain behind the foreground dialogue. The Bold font masks match 41 rows for each of seven name cases. Thomas as Luna and Sarah start at power-on. The other spellings use an emulator checkpoint with the name bytes supplied for each run.

The input tape differs from Basil at 36 samples in the kitchen. The new presses all last four samples. The event returns to 84C on schedule. No game input routine changed. The 137,415-frame route to Pidona retains all 58 common stills, 24 party samples, 13 victory times and the money sequence. It ends with the Pidona Jewel and 2,620 aurums. This tests one fast sequence of presses. Players can read at their own pace.

## Castle Leonid

[Both guest greetings](thyme-castle.md) use Steam records 45770 and 45855. The separate 79,980-frame replay branches after the first audience and walks into the guest rooms. Four assisted checks use the original party lookup and cover the male and female replies, including edited names. The controller visit to 4DD adds a record of reaching that script. It still has Japanese dialogue. A recorded visit alone cannot establish full translation.

The story ledger now includes 389 Steam records across 142 scripts. Eight opening routes and their extensions reach 154 scripts, 80 of which have English entries. There are 1,442 leads to investigate. These counts exclude much of the non-dialogue work. They do not measure the percentage of the game translated.

### Next scene

The [bedroom check](../tools/thyme_bedroom.py) matches all five remaining Japanese records exactly and identifies the seven pauses below in the Thomas recording. The time ranges measure the interpreter position, including text drawn on screen. They do not measure the minimum reading time available to the player. These lines remain Japanese in Thyme.

| Steam record | Location | Wait frames | Substitution in English |
| --- | --- | --- | --- |
| 45974 | 42:7881 | 77578–77709, automatic | Monika |
| 45990 | 42:78A4 | 77818–77825 | Steam uses “Milady” |
| 46000 | 42:78B6 | 77858–77885 and 77904–77915 | None |
| 46010 | 42:78D7 | 77934–77945 | Monika |
| 46020 | 42:78EF | 78040–78065 and 78084–78095 | Julian |

See [Monika’s introduction](../work/thyme/aligned/castle/trial/t77705.png), [the question](../work/thyme/aligned/castle/trial/t77942.png) and [the guard offer](../work/thyme/aligned/castle/trial/t78064.png). The [tests](../tests/test_thyme_bedroom.py) pin the control bytes and the expected source substitutions. The next step is to check each branch with the English wording and edited names.

## Combat and menus

The [revised dispatcher](thyme-aligned.md) lets low item sources keep the previous path. Five newly covered action panels each last 34 frames. The [forest checks](thyme-forest.md) match all eight item uses and all 360 paired exits, including 286 same-frame contacts and 74 pairs with no contact. Julian’s 25,300 recorded state samples match. [Three pictures](../work/thyme/aligned/combat/lighting/index.html) differ by 42, 42 and 21 pixels of forest lighting on row 5.

The [42 spells](../work/thyme/aligned/spells/index.html) include 125,830 brightness writes. Against Basil, three of 80 brightness logs differ in horizontal clock position during vertical blank. The 74 changes are at most 16 clocks. Both the scanline and brightness agree. Repeating just these three cases with battle changes alone reproduced the Thyme logs. Removing those changes reproduced Basil. The spell gallery separately compares the full set against its earlier reference.

[Equipment](thyme-menu.md) uses ten-pixel defense changes and keeps both original sign positions for this trial. [Sign spacing](../work/thyme-menu/paired/signs.html) remains open. Checks cover seven Equipment cases, eight formations and two Skills routes.

## Verification and local export

The [builder](../tools/thyme.py) recreates the image from verified Basil and makes comparison images omitting each of the castle, battle and Equipment changes. The [combined checks](../tools/thyme_checks.py) verify all four images against the recordings. The routing checks cover 3,072 selectors and 244,226 probes. Save checks cover three cores, nine writes, 27 reloads, six player-name imports, 24 companion imports and three subsequent writes and restarts.

With the supplied private files and local recordings, rerun the checks and rebuild the report with the following commands.

```sh
python3 -B -m tools.thyme_preview --stage
python3 -B -m unittest tests/test_thyme*.py
python3 -B -m tools.juniper_journal --preview
```

The first command refuses a conflicting staged image. The last one separately verifies and refreshes the standard Juniper Events pair. Physical testing of Thyme remains open.
