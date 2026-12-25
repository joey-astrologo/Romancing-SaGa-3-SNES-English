# Travel plans at the Loanne pub

[Before and after](../work/cumin-travel/final/index.html) · [Replay data](../work/cumin-travel/final/results.json) · [Ordinary replies](cumin-sisters.md)

This private emulator study follows Sarah and Ellen’s conversations. It uses SHA-256 `c1ceea15d8dbe9d0a8d039d727712bcdfe4ff15c96b063f41fb47a4678bf1864`. Chervil remains the playable 8 MiB trial.

## Matching the voices

| SFC event | Steam line | Speakers in the remaster | Original entry | Trial entry |
| --- | --- | --- | --- | --- |
| 490 | 50600 | Julian, Khalid, Sarah, Ellen | FB:3381 | 53:DFF0 |
| 492 | 50658 | Julian, Thomas, Sarah, Ellen | FB:33AF | 53:E0C4 |

The Japanese scripts call B8B and B8C for grammatical endings. The source check expands those endings and matches the original words for each speaker. English uses the sentences from the same Steam records, including “Tom” as written. Flag A9 at 7E:F4BE selects the voice. The number here differs from the player slot at 7E:F000. Pidona still uses the place substitution and Khalid still uses the NPC name instruction. Unlisted voices retain the native Japanese path.

The tests cover every decoded incoming reference to these two events. Each has one explicit call on the stack before the name is read. The text renderer therefore sees the substitution at depth two. The first implementation used a shallower return and left Japanese in both names. The corrected reader checks the event, bank, limit, return address, length and actual name bytes. Julian’s existing announcement keeps its own exact ID and bank checks.

## Timing and tests

The first working English version used a separate return after each reply. That delayed the next menu by one frame, changing the highlight color in 16 of 24 comparisons. The final script shares the original pause and newline at the event limit. Ellen’s last branch falls through directly. An unnecessary zero-distance jump there had changed the background animation phase. The 24 three-line replies take two extra frames to scroll after the pause. The next button press and return to play still occur on the same frames. The other 90 replies resume on the original frame.

All 114 pairs match on controller inputs, party checksums, random cursor, movement and final screen. All 24 menu comparisons match both option rows including the selected color. Two captures taken before the menu differ by 45 pixels at the fire and shelf in Julian’s 482 branch with Tom. The eight unlisted speaker settings retain the original lettering and show the advance arrow at a different blink phase.

Mesen checks 3,094 prior inputs. All eleven earlier substitutions match through the clock. The 43 synthetic fallback cases with a different duration keep their registers and destination. Eight new substitutions succeed. The other 68 inputs cover malformed fields and mismatched event IDs. Only two of the 3,072 selector readings and 75 of the 229,379 marker readings change.

The replay starts at the existing controller checkpoint. The walk and earlier palace recording are compared separately. The 16 Thomas visits and 32 ordinary Sarah and Ellen visits use the same inputs and captures as the preceding study.

- The voice tests use 80 pairs. The sisters have eight name settings and two schedules. Other voices use a test flag while the table conversation is open. Eight checks exercise the unlisted settings.
- The remaining 34 pairs temporarily replace the interaction number at 7E:DB52 and set player and trip flags. They cover 465, 46E, 477 and 482. Three menus have both choices checked with both destinations and two input schedules.
- These are assisted tests. Whether ordinary play ever reaches Khalid’s version of 490 or Thomas’s version of 492 remains open. Some surrounding dialogue and menus still use Japanese. The story tracker excludes all assisted visits.

## Recheck

Run `python3 -B -m tools.cumin_travel_check` and `python3 -B -m unittest tests.test_cumin_travel`. To record in a fresh workspace with the preceding evidence, first run `python3 -B -c 'from tools.cumin_travel_check import record; record()'`. The final comparison reuses the unchanged controls from the shared-pause experiment. Their image hashes, inputs and full traces are checked together with the new recordings.
