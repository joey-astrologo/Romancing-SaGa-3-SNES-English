# Persimmon · Godwin’s forces and Julian’s summons

[Before and after](../work/persimmon/index.html#scenes) · [Checks](../work/persimmon/verified.json) · [Tests](../work/persimmon/tests.log) · [Progress](../work/cumin/progress.html#pace)

## The optional Sitrep

Steam 62067 takes 898 pixels before wrapping. The earlier [two-page experiment](army-sitrep.md) changed troop positions for some early inputs. A new timed trial also changed combat samples on Citron. The final version keeps one window, the same wording and the original single advance. Only the third choice in 85D changes. At FC:3282, 09 77 sends the report directly to previously empty 977. The battle, preparation and standby destinations are unchanged.

The four rows use 206, 218, 216 and 191 pixels including their outline allowance. The middle two rows wrap automatically. A new blank with advance two at FA:5AD6 uses 64 zero bytes at ED:E580. The result has three clear pixels between words. All 3,885 foreground pixels agree with independently composed Bold words. Two trailing spaces inside the last row’s tenth and eleventh blocks restore processor timing at battle entry. Neither changes a visible position. The field script reaches its end at input sample 39,544, seven frames after Citron. Both return to orders at 40,045 and enter 85C at 40,377 in all four schedules. No random number, troop, controller or save routine changed.

The [replay](../tools/persimmon_replay.py) restores the earlier Snes9x camp checkpoint on both images before input 39,480. The extra inputs below are five-frame A presses while the text appears. The ordinary advance starts at 39,918. Sample numbers here refer to the next input, so a state reported at 40,377 follows frame 40,376.

| Extra A begins | Last sample | Result on both images |
| --- | ---: | --- |
| None | 51,010 | Defeat and return to character selection |
| 39,514 | 51,630 | Victory and return to Loanne |
| 39,525 | 51,630 | Defeat and restart |
| 39,526 | 43,000 | Defense command |

Across the four schedules, 35,770 paired samples match for the entire 7F bank, the word at 7E:0361, the random cursor at 7E:F30D and 7E:F000–F4FF. The field comparison checks 10,957 additional samples of the latter range and script position, with the expected change of script during the report. Thirty-three out of 35 pictures match byte for byte. Only the two Sitrep pictures change. The recordings cover these input schedules, with no claim of identical timing for every possible press.

## Palace

Steam 72987 calls Julian as NPC 00 in Mikhail’s and Monika’s interviews. B70 keeps the manual pause and the rest of the original movement instructions. The Snes9x checks select the two branches using the [Chicory fixture](../tools/chicory_assist.py). Both 8,798-sample comparisons agree on field position, party state and inputs. The Japanese name lookup adds five samples at deeper call depth. The following B71 interview images match at 80,600 and 80,700.

Reserve 61:0068–00AA and 61:50D0–51DD including zero lookahead bytes, the two directory entries and their bank 61 marker bits. Run `python3 -B -m tools.persimmon_scene` for missing captures and `python3 -B -m unittest tests.test_persimmon` for focused verification.
