# Mikhail promises a reward

[Compare the windows](../work/camp-cedar-review.html) · [Builder and verifier](../tools/camp_cedar.py) · [Loanne renderer](../asm/camp_cedar.asm) · [Tests](../tests/test_camp_cedar.py)

Line 60902 follows [Monika’s introduction of her escort](camp-vale.md). Mikhail thanks the group and promises a reward before [ordering the departure for Loanne](camp-north.md). The four-row window scrolls twice between the two input stops.

| Input stop | Text |
| --- | --- |
| First | I am indebted to you all for<br>protecting my dear sister. |
| Second | I'd give you a king's ransom,<br>but here, far from the palace,<br>I have little to offer. I pledge to<br>reward you on my return to Loanne. |

The first sentence keeps the Steam wording. The second part condenses two Steam pages into the remaining SFC input stop and keeps the Japanese script’s reference to Loanne. The builder verifies the English source, the Japanese location instruction and the original SFC script.

## Timing and placement

The first two rows take 19 blocks and one line break. The second page takes 39 ordinary blocks, six dispatches for the place lookup including the return, and eight frames for four line breaks including two scrolls. Both cartridges take **20 frames** before the first pause and **53 frames** after the first advance to reach the second pause.

Snes9x replays start at power-on with blank FF save data. A second Julian schedule delays a later button press. Both waits and both advances match Grove in every pair.

| Hero | First pause | Advance | Second pause | Advance |
| --- | ---: | ---: | ---: | ---: |
| Mikhail | 6,357 | 6,361 | 6,414 | 6,421 |
| Julian, both schedules | 25,677 | 25,681 | 25,734 | 25,741 |
| Khalid | 23,427 | 23,431 | 23,484 | 23,491 |

The verifier checks 71,020 paired frame samples, modeling each dispatch in the two versions of the speech and accounting for the earlier script prefix moving by 210 bytes. Of 123 screenshot pairs, 115 match byte for byte. In the other eight the verifier checks every foreground pixel against the Bold font and requires identical pixels outside the translated rows.

## Live place and assisted replays

The SFC version places Loanne at the start of the fifth row. The English pledge puts it at the end of the sixth. The game reads slot 8 and draws four glyphs from the name buffer 21 frames later. The [renderer](../asm/camp_cedar.asm) checks the bank, event, event end, saved return address, spelling, length and cursor before drawing those four blocks. The builder composes the entire last row before splitting out the final 64 pixels, so the name and period follow the surrounding letters naturally.

The [Mesen fixture](../tests/mesen/camp_cedar.lua) redirects an interaction in Katarina’s room into event 852. It runs with the default name and two temporary substitutions for Monika. These checks bypass the name-entry screen. All three cases verify the earlier names, the new Loanne lookup, later dialogue, the nested supply event and item grants.

| Assisted replay | Grove | Cedar |
| --- | ---: | ---: |
| First pause | 9,189 | 9,189 |
| First advance | 9,342 | 9,342 |
| Loanne buffer | 9,369 | 9,390 |
| Second pause | 9,395 | 9,395 |
| Second advance | 9,522 | 9,522 |

The verifier compares the tile maps, patterns and visible ink of pages 7 and 8. The other 33 page snapshots and the guard snapshot must match. The different lookup times leave the next window’s opening frame unchanged.

## Storage and reproduction

Event 852 starts at ED:60CB and ends at ED:6A92. The builder updates four existing renderers for the relocated prefix. The new guard occupies 107 bytes starting at EF:C5D0. Its four masks occupy EF:C650–C74F. The [storage watch](../tests/mesen/camp_cedar_space.lua) checks the extension and the entire reserved renderer range, including HiROM mirrors, during the default Grove replay. This covers that route only.

The 52 scripts contain 113 translated passages and 1,527 markers. The probes check all 3,072 selector lookups and every marker. The seven tracked script gaps total 3,123 bytes, including 203 bytes immediately before event 852.

Run the standalone comparison with the project’s local inputs, assembler and emulators.

```sh
python3 -B -m unittest discover -s tests -p test_camp_cedar.py
python3 -B -m tools.camp_cedar
```

To recheck the saved standalone run, use `python3 -B -m tools.camp_cedar --recheck work/camp-cedar`. The dialogue-only trial SHA-256 is `b4ed2ec8ca0d447376c0ab599698645281d8fe6b31f10a8e4486ac927708614f`. The integrated comparison uses the same verifier with Grove as the parent and the combined Cedar cartridge as the trial.
