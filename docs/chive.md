# Chive bow commands

[Pictures and measurements](../work/chive/paired/index.html) · [Results](../work/chive/paired/results.json) · [Earlier experiment](caper.md)

Chive starts with the independent fifth-row shortcut fix. It adds Rapid Volley in row three and Id Break in row four of the seven-cell command list. Both use the same Bold letters and Steam skill records checked for Caper. This is a private emulator trial. The two provisional Sorrel layouts remain in its parent. Chervil and Juniper Events remain available for play.

## Timing and scope

The combined Caper experiment changed later gameplay in all three controller recordings. Chive leaves panel measurement, the shorter lists and sword commands alone. The ROM uses the original seven-cell draw path in bank 6A. It checks the source bank, command type, width, origin and row before copying a strip. A separate return handles B after Defend or Flee. The extra branch for Shadow Weave replaces one loop in each of its two rows.

We varied the drawing delays on short replays of the bow menu. The selected counts are 1,564 for Rapid Volley and 1,420 for Id Break. Neither depends on the protagonist, game state or frame number. The final build has SHA-256 `5b3cbacff7bf2c9c706fe347c69320c759c50853600e23773cc1b80c107bee1c`.

## Evidence

- Thomas, Sarah and Ellen reach Julian on the original inputs. All 541,143 recorded frames per image agree on controls, party data, timer, field and random cursor. Of 59 screenshot pairs, only two rows in the pass capture change.
- The complete work RAM digests agree throughout Thomas and Sarah. Ellen has 20 intervals of 26 or 31 frames each, totaling 580 differing samples. All start as the bow menu draws and end before the next menu. Short replays of each appearance match the corresponding power-on logs byte for byte. Only the two English labels change in each additional screenshot pair.
- Four separate checkpoint runs exercise Defend and Flee on each row. Each shortcut and each restored row matches the expected Bold pixels. These runs and the 20 additional pictures do not increase the power-on count.
- Mesen compares 32 assisted draws and six width probes. All draws return on the original frame. The final clock readings differ by 58 master clocks for Rapid Volley, −304 for Id Break and 44 for a deliberately misplaced Knee Split. The other 29 match. All six measured widths agree. These checks establish the observed behavior on these routes. They do not establish cycle equality or full-game coverage.

## Reproduction

Run `python3 -B -m tools.chive_check` to rebuild the report from local evidence. Run `python3 -B -m unittest tests.test_chive_commands tests.test_caper_commands tests.test_caraway_commands tests.test_cumin_walk tests.test_cumin_progress` for the related regressions.

To record fresh evidence in an empty output directory, call `tools.chive_replay.record`, `clocks`, `checkpoints` and `panels` in order with the same root. The input tapes, Caraway survey and fifth-row image remain private.
