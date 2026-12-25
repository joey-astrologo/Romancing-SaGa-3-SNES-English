# Carob · Julian visits Sarah

[Compare the two builds](../work/carob/paired/index.html) · [Recordings](../work/carob/paired/results.json) · [Project report](../work/cumin/progress.html)

Carob builds on [Mint](mint.md) and keeps the two provisional Sorrel layouts. The trial SHA-256 is `d94bc124c5b752dbebaab00ee6cd636d2b2730f5f72f0699a5398472d74c5c3e`. Chervil and Juniper Events remain the playable builds.

## Script evidence

| Event | Steam lines | Purpose |
| --- | --- | --- |
| 483 | 49976, 49986, 49990, 49998 | Sarah asks Julian about his plans, both choices and her acceptance |
| 493 | 50701 | Julian has yet to decide where to go |

The Japanese records match the original bytes. The first choice uses the character table’s FA entry, which already includes its English question mark. The trial uses the existing 4F 5C name test and the live edited name template. The stock and typed Julian pictures match exactly. Both paths keep the comma on the same line as the name.

The initial [unpaused trial](../work/carob/first/trial/493/stock/150/0/page1.png) lost the first row and repeated part of the invitation outside the window. The fix uses Steam’s pause and the same scroll as the other two travel replies. Both callers need one more advance when neither destination is selected. Tests leave the original button schedule in place for Tom and Khalid. On the fallback route, the control has no advance at the additional pause. The menu selection and final press happen on the same frames in the two recordings.

## Verification

The 120 pairs start from the Loanne pub turn with the interaction ID, speaker, player identity, party flags and name set in RAM. Sarah has nine name cases, three travel plans, two reading intervals and two answers. Ellen uses the default name with the same six route and answer combinations at both intervals. Her other text stays Japanese. Keep these assisted visits outside the eight-opening ledger.

The comparisons cover 123,780 frames per cartridge and 1,248 screenshots. The tests compare 598 English windows with Bold glyph masks, including the selected row. Highlight brightness pulses and the fallback scenes have small animation differences in the flames above the windows. The final images, party data, random cursor, player position and return to control match. All 3,072 selector entries and the full bank 53 marker probe agree with the travel baseline after accounting for two new event ranges and 51 new markers.

Run `python3 -B -m unittest tests.test_carob tests.test_cumin_travel tests.test_cumin_progress` to check the saved evidence. To make fresh recordings use `tools.carob_run.record` with a new directory, then run `tools.carob_run.pub.p.probes` there on the same cartridge. The report generator reads the paired directory.
