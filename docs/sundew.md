# Sundew · Pidona Old Town

[Comparison gallery](../work/sundew/index.html) · [Verification data](../work/sundew/verified.json) · [Spacing review](spacing-review.md)

## Field text

[At Muse’s bedside](../work/sundew/3c8607d7/story/index.html) adds 20 active Steam records in 557–55F and 562–564. Thomas’s 140,400-frame walk from power-on reaches the house without changing the first visit. For the later scenes each side resumes at the door with quest flags set. These visits cover the children, Charl’s explanation, eight speaker variants, three choices, party limits and the slower confirmation leading into the dream. The 21 paired recordings cover 198,576 frames per side, 174 English panel checks and 737 text positions.

[Into the dream](../work/sundew/3c8607d7/dream/index.html) adds 13 records in 567, 570 and 574–57B. Six residents can be reached by walking with ordinary controls. Divine Order news, Charl’s offer and the dream itself use later quest flags. The 16 pairs cover 162,802 frames per side, 30 panels and 372 text positions. The arrival question takes one extra frame to draw and retains its full 132-frame automatic pause. The same two inputs reach B49 at frame 145,846. A continuous playthrough of the later quest is still needed.

[Bedside notes](pidona-story.md) · [Dream study](pidona-dream.md)

## Battle tests

Lightspeed keeps the original right-hand window with 41 clear pixels on each side. The title appears for 34 frames on each of two schedules. Checks include a 54,350-frame replay, 11 CPU checkpoints and 17 isolated caller probes. [The held trials](marigold.md) explain why three spoken techniques and the government warnings remain outside this build. The outpost test now covers 15,700 frames through the return to the palace.

## Reproduction

Run from the project root with the retained private files.

```sh
python3 -B -m tools.sundew_stage
python3 -B -m tools.sundew_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_sundew tests.test_marigold tests.test_pidona_story tests.test_pidona_dream tests.test_verbena_speed tests.test_hibiscus_threats tests.test_cumin_progress
```

The release verifier reconstructs each control, checks both edit orders and applies the IPS to Japanese v1.1. The safety checks include 12 startup cases, nine saves, 27 reloads, 171 save screens, six legacy imports, 3,072 selector lookups, 539,141 routing probes, 12,288 upper-bank boundaries and two 74,184-case reader sweeps. The bank 4D map grows from 2,567 to 3,676 active text positions. The 57,360 kitchen timing checks, ten palace recordings, 12 workshop visits and earlier government menus remain in force. Physical testing is deferred.
