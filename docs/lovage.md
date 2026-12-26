# Ellen returns to Khalid

[Comparison](../work/lovage/paired/index.html) · [Measurements](../work/lovage/paired/results.json) · [Sumac](sumac.md)

Lovage adds Steam entries 49492, 49499, 49509, 49514, 49517, 49526 and 49536 to events 474 and 475. The experimental image now has 533 records in 185 scripts. The original eight-opening audit stays separate. Chervil remains the playable expanded trial while the Sorrel layouts are under review.

## Route from power-on

Both Snes9x runs start with fresh SRAM and the custom name Luna for Ellen. No checkpoint or edited flag is needed for either visit. Ellen first gets a short greeting from Khalid. She walks back to Julian and talks to Thomas and Sarah before visiting Khalid again. The conversation at Thomas’s table in 46B, 46C and 46D still needs English. The controller recording provides a path to all three. The early Down press at 227,911 precedes the menu. The first choice is still selected when Ellen answers. Adding Down at 228,326 selects the second choice, recruiting Thomas and Sarah and returning control at 229,254 in a separate checkpoint run.

| Interaction | Talk button | Return to play | Flags at start |
| --- | ---: | ---: | --- |
| First visit to Khalid | 224,710 | 224,916 | 1C 11 10 |
| Julian | 225,246 | 226,452 | 1C 11 10 |
| Thomas and Sarah | 226,816 | 231,694 | 2C 11 10 |
| Return to Khalid | 232,227 | 234,033 | 2C 00 10 |

All 234,527 frames per cartridge agree on the logged gameplay fields. The game inserts Khalid into slot two and finishes with 2C 00 A0. The original opening is checked in full up to frame 224,598. After that, the test compares event, map, position, activity, random cursor, time and party state. The text cursor, script limit and scratch memory can differ. Two extra three-frame presses begin at 232,327 and 232,927. The first divides the six-line opening after the first sentence. The second restores the pause between 49509 and 49514 in Steam. The exact return times apply to this input schedule. Players can spend as long as they need on each page.

## Movement and display

The two movement commands are unchanged. A first test put them on opposite sides of four English blocks, which left Ellen at 138 for a second frame. Two blocks followed by two native skips instead preserve the four original interpreter operations without that stall. The commands begin at 232,854 and 232,860. The step passes through 138, 140, 142 and 144 on consecutive frames from 232,859. Both speakers’ windows now show English through the shared ship directions from 470. After the exchange 62 pixels differ in two animated decorations. The party and the rest of the screen match.

Three additional paired checks start at the first visit and edit only the flags. Either character still available leads to the greeting in 475. Having Thomas in the party leads to 46F, 471, 490 and 472. All seven screenshots for the latter path match Sumac exactly. The checks include 52 captures and 19 English window checks across the full and assisted routes. Keep the other copy of the greeting in 476 out of the count until a caller is established.

## Verification

The new scripts occupy file offsets 53F450 through 53F748 including separators. The selector and marker comparisons check 3,072 and 229,379 routes, with two new scripts and 149 marked blocks. The original 474, 475 and 476 remain intact at their Japanese locations.

Run `python3 -B -m tools.lovage_check` to verify recordings and refresh the gallery. Run `python3 -B -m unittest tests.test_lovage tests.test_sumac tests.test_pepper_walk tests.test_cumin_progress tests.test_pepper tests.test_carob tests.test_cumin_travel` for the related regression checks. Re-record with `tools.lovage_run.record(root)` and then `tools.lovage_run.alternatives(root)` using an empty destination. The checker reads `work/lovage/paired`.

Private emulator trial SHA-256 `c22a0e1a67f50e4fe24cac3b5a9fd5cf2ab0f7a029b2dd841397d6cab021deae`.
