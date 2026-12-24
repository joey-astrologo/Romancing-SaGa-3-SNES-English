# The Tornado in the war camp

[Compare the screenshots](../work/camp-trial-review.html) · [Builder and replay](../tools/camp_trial.py) · [Tests](../tests/test_camp_trial.py)

The trial adds Steam line 61099 to the Menus image. On the three opening paths the speech appears just after Khalid agrees to serve for pay. All three rows fit in the 224-pixel-wide window. The following Japanese page includes a live name and remains unchanged.

## One exception to the close rule

In event `852` the game clears the current window with `4F40` immediately after the input pause. This resets the column, row and phase while keeping the window open. The regular compiler requires a close. This experiment accepts only the reviewed sequence at file offset `3C2829`, including the following `3B08` name substitution. The general batch and its reference fixtures remain unchanged.

The rows measure 214, 201 and 131 pixels, using 14, 13 and 9 blocks. The first row wraps automatically. One newline and one timing skip bring the total to 38 dispatches, the same as the original Japanese speech. The event grows by 131 bytes. The 15 subsequent scripts in that bank move by the same amount. The resulting pool sizes are 7,971, 8,157 and 7,985 bytes out of 8,192 each. The trial keeps the stock event bytes intact, updates the directory and marker bits, and round-trips a patch in memory against clean Rev 1.

## Normal play

The [field replay](field-dialogue.md) selects the protagonist at power-on. Julian and Khalid cross the forest and win the Garuda battle. Mikhail reaches camp through his own opening. Each pair below starts from blank FF save memory in Snes9x. No game state is supplied.

| Selection | First speech draw | Pause | Clear | Next page captured |
|---|---:|---:|---:|---:|
| Mikhail | 7,266 | 7,304 | 7,321 | 7,370 |
| Julian | 26,586 | 26,624 | 26,641 | 26,690 |
| Khalid | 24,336 | 24,374 | 24,391 | 24,440 |

Four comparisons include Julian a second time with the input change below. Across 71,020 paired frame records the event, map, coordinates and active flag match. The verifier maps relocated script cursors and limits at each frame, including every dispatch in the edited speech. Of the 43 screenshot pairs, only the four instances of line 61099 differ. Each shows all 2,350 expected Bold text pixels at (16, 15), with identical pixels outside the text area.

**Julian's input timing.** On the old four-event pilot the cursor stays at the end of the live-name buffer `7E:D571` for frame 27,086. Menus and this trial have already returned to `FC:2A3F`. The next pause starts on 27,088 on the pilot and 27,087 on both newer images. The usual A pulse on 27,090 advances the newer images and misses the pilot's input window. The [previous replay](field-dialogue.md) saw the resulting 30-frame difference.

Moving only that four-frame pulse to 27,094 makes all three leave the pause on 27,095, enter map `253` on 27,259 and select event `B3E` on 27,501. The regular route still tests the original input timing. The late pulse is an additional control. It demonstrates when the paths converge. It does not establish the CPU cause of the initial extra frame. Background actors can be at different positions between the pilot and Menus.

## Separate emulator checks

The Mesen selector probe verifies all 3,072 event lookups. A second probe checks 24,576 script addresses with 1,167 English markers and 16,390 negative controls. These probes use disposable instrumented cartridges.

A separate Mesen fixture enters event `852` from the castle. Japanese Rev 1 and the trial both pause on frame 13,346, clear on 13,482 and reach the live name on 13,483 with the window still open and its cursor reset. The test checks all 224 tiles of the English page, identical data for the next page, the call into `853`, the supply grants and the saved return cursor. These checks do not replay each moved event through its own quest.

## Reproduce

```sh
python3 -m unittest tests.test_camp_trial tests.test_field_dialogue
python3 -m tools.camp_trial
python3 -m tools.camp_trial --recheck work/camp-trial
```

The second command creates a fresh directory under `work/` and updates the gallery. Give the third command the saved directory to recheck. The standalone Menus-based trial has SHA-256 `d55c880d3d196892f6b70113886230eee9f042e8bce82c99d9f3479f1312dcd1`. The tool exports no ROM or patch.

For a combined experiment, `camp_trial.build(parent)` accepts an existing Menus-derived six-value build tuple and returns the same structure. `camp_trial.run_variant(root, menus, trial)` records and verifies the new trial against Menus in a fresh directory. `camp_trial.verify(root, menus, trial)` checks saved evidence.

## Combined comparison

The combined experiment with stats and techniques exposed an earlier interaction. In the first version, Julian stopped moving at (256, 88) on frame 10,001 and entered an extra forest fight. Including the stat reader at `C5:D5FA` with its required code and tiles reproduced that encounter. Keeping the other six stat calls and removing only this one restored the Menus screenshot at 10,100. Checking the menu mode inside the new routine still altered the forest route. The shared reader is also called during character creation.

A second test moved the call into equipment setup at `C5:591F` and restored the routes. Pixel checks then showed that the normal equipment stat list already draws the totals. The [Commands preview](preview-commands.md) therefore preserves the original calls at both `C5:D5FA` and `C5:591F`. It passes the four Snes9x schedules with 71,020 observed frame records and 43 screenshot pairs, including both trips through the forest. Other possible encounters remain open.
