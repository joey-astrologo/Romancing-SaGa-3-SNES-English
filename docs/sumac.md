# Thomas and Khalid at the Loanne pub

[Before and after](../work/sumac/final/index.html) · [Measurements](../work/sumac/final/results.json) · [Pepper recordings](pepper-walk.md)

Sumac translates both invitations and menus (466 and 46F), both sets of ship directions (467 and 470) and both farewells (469 and 472). Fifteen additional Steam records bring the experimental image to 526 records across 183 scripts. The eight-opening audit remains separate. Sumac inherits Sorrel’s two provisional layouts.

## Controller checks

Julian travels from power-on to Loanne and visits both tables. The first invitation offers two choices. After Julian accepts, the second character hears his existing travel plans in place of a menu. The same controller recordings ran on Pepper and Sumac in Snes9x.

| First recruit | Frames per build | First return | Second return | Final flags |
| --- | ---: | ---: | ---: | --- |
| Thomas | 138,297 | 136,603 | 138,072 | C1 1A 00 |
| Khalid | 138,305 | 136,586 | 138,080 | C1 10 A0 |

The two recordings agree on map, position, input, activity, clock, random cursor and party data. Three shared Japanese grammar calls now resolve in the local speaker branch. The comparison accounts for their event IDs, script cursors, stack depth and working memory. The Japanese helpers remain unchanged for other callers.

Another 72 paired recordings use checkpoints and set names and party flags. These cover Julian and Sarah making either choice at both tables, plus Ellen’s committed answer to Khalid. The eight name cases include the default, a typed match, JulianA and eight W’s. Typed and stock spellings match in all nine comparisons. On Sarah’s visit to Khalid only the two animated decorations change, by 43 pixels.

The 73rd assisted pair reaches 470 through Ellen’s separate exchange in 474. [Two lines](../work/sumac/paired/late/trial/t137143.png) left part of the Japanese invitation above the directions. [Three lines](../work/sumac/final/late/trial/t137143.png) replace that text with the same Steam words. The other speaker’s window stays Japanese pending 474. Khalid joins and control returns at 137,769. The assisted checks add 79,100 frames per build. Altogether the comparison uses 950 captures and checks 559 English windows.

## Implementation

The six scripts occupy file offsets 53EA00 through 53EE7C including separators. The table at 69:9800 gains 201 marked blocks. The marker and selector probes cover 229,379 and 3,072 routes respectively. The invitation still uses the live name, and the two farewells use the original speaker tests. The shared apology uses the matching Japanese voice variants in 36679 and 36706. See the [editing note](editorial.md). The original scripts, menu branches and recruitment commands remain intact.

Run `python3 -B -m tools.sumac_check` to check the saved evidence and regenerate the gallery. Run `python3 -B -m unittest tests.test_sumac tests.test_pepper_walk tests.test_cumin_progress tests.test_pepper tests.test_carob tests.test_cumin_travel` for regression checks. To record new evidence, use an empty directory for `tools.sumac_run.record(root)`, then `assisted(root/'names')` and `late(root/'late')`. The checker reads `work/sumac/final`.

Private emulator trial SHA-256 `56ebe70dc9ef96b08f3b229c0b8eedb78d6892ee045c9fa72e3d9be1e81d35ae`.
