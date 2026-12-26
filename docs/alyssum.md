# Alyssum · Loanne, Pidona and Yarmouth

[Comparison gallery](../work/alyssum/index.html) · [Test results](../work/alyssum/verified.json)

Private 8 MiB ExHiROM based on Calendula. The patch requires an unheadered Japanese v1.1 image. Hardware testing remains deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Alyssum-ExHiROM.sfc) | c750043a751d74630319a7239265e7a956a1c3569420e19a01fa9f61db90bc29 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Alyssum-ExHiROM.ips) | 203a012800a7c59c8636b37d454d0b5894f485f0ee61ab73cc1fb5c3a96a6fbd |

## What you can play

[The Brewing Loanne](../work/larkspur-pub/6508997b/index.html) has 14 records in 497–49B. The three patrons, bartender, Myules discovery and both party outcomes have 11 combined replays and 34 captures. The combined recordings match the isolated English trial. [Larkspur notes](larkspur-pub.md) cover the added Steam pause and the later end of the timed line. Keep the port clue on the [editing list](editorial.md).

[Fullbright’s offer](../work/alyssum/c750043a/firm/index.html) uses 13 Steam records in 542–545. The walk resumes the Flax rescue at tick 169770 and proceeds to 52A, then to Fullbright upstairs. Nine pairs include both refusals, a slower reading pace, a return visit, an exit, three name fixtures and the assisted guest branch. The first offer and explanation use seven additional manual stops. The replay adjusts the refusal input by two ticks or a late advance by nine to compare the two flag writes at the same time. All 176 panels and 718 positions were checked. Four stationary captures differ only in the animated fireplace. Leaving the room gives an identical screen.

[Yarmouth and the Seahawk](../work/alyssum/c750043a/seahawk/index.html) add 13 records in 61F–623, 628, 62A and 62C–62D. Two controller recordings run from power-on. Each side uses its own state at 28610 and 29690 to visit six residents and try all three menu options. Two assisted repeats set bit 04 in the low nibble at F4D6 for the D9 branches. Those return 621 and 628. The other visits use unmodified state.

The menu is ready at 29818 on both builds. Two extra presses in 79088 let the player read all three Steam pages. Both return control at 30540. The 58 different exit pixels are confined to the fires and match a control captured two frames earlier. Tatyana declines to part and both party members stay. The separate refusal frames are linked to the isolated route by identical per-tick traces.

## Open questions

Scripts 634 and 635 are still uncounted. Neither two-byte event number occurs in the original map record area 380D00–38FFFF in the usual big-endian event format. There is no direct 0634 pair in the event scripts. The 0635 pair in 554 crosses a command boundary at 3B77A6. This leaves indirect dispatch and script fall-through open. Do not force a pub scene into the playable image.

## Verification

The three overlays add 1,198 positions, bringing bank 75 to 2,476. Both Pidona and Yarmouth have a separate control that includes the other two layers. Run `python3 -B -m tools.alyssum_stage` to reconstruct the private image, verify the patch and check retained evidence. Regenerate the review with `python3 -B -m tools.alyssum_report`.
