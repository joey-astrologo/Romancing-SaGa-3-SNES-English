# Caraway battle commands

[Before and after](../work/caraway-commands/joined/index.html) · [Measured results](../work/caraway-commands/joined/results.json) · [Parent routes](cumin-walk.md)

The private emulator image has SHA-256 `a4b37f156a1d34cdead27706d8cbf8e4b4c362dbf093be6f6df4d8571164ca8b`. It inherits the travel trial and the two provisional [Sorrel layouts](sorrel.md). Chervil remains the 8 MiB playtest. The 4 MiB build and IPS remain Juniper Events.

## What the player sees

The builder checks the SFC bytes and both Steam languages before drawing item 68 and skills 132, 130 and 16 with Bold. The eight verified positions use the following panel widths and rows, counting from the top.

| Label | Width in cells | Rows |
| --- | --- | --- |
| Longbow | 7 | 1 |
| Id Break | 7 | 2, 3 |
| Shadow Weave | 7 | 2, 3 |
| Knee Split | 4 | 3 |
| Knee Split | 5 | 4, 5 |

The command list and the restoration after canceling Defend or Flee call different drawing routines. Both need the same replacement. The renderer measures the original row, skips one temporary glyph and copies the two English tile strips. Its guards check the source bank, pointer, record length, width, origin and row. Commands outside these cases continue through the previous renderer.

## Timing and verification

Early versions looked correct but changed later battles. One diverged on Sarah’s route at frame 58,570. A later revision passed the river and diverged at 125,125 on Sarah’s route and 144,492 on Ellen’s. The final version adjusts the time spent drawing each row. Switching weapons uses a different Longbow draw phase. The extra two NOPs and the shorter branch add 22 master clocks on that path. No combat or randomization routine was edited.

The Snes9x control is the preceding travel trial. Both images run the same inputs from power-on. Every sampled event, map, position, script pointer, active state, random cursor, clock and party digest agrees. The comparison keeps the whole work RAM digest separate because rendering changes scratch data. The full memory images differ at the indicated number of samples.

| Route | Frames per image | Different RAM digests | Screenshot pairs |
| --- | ---: | ---: | ---: |
| Thomas | 116,821 | 1,537 | 18 |
| Sarah | 198,283 | 6,362 | 20 |
| Ellen | 226,039 | 2,237 | 20 |

Three more paired replays resume from Sarah’s checkpoints. Nine screenshot pairs include B after Defend on Longbow, Shadow Weave and Knee Split and B after Flee on Id Break. The checks compare the Bold ink and reject changed pixels outside the intended rows. All 67 pairs include the controls.

Mesen uses assisted draws from one command checkpoint. Nine tests cover the eight placements and weapon cycling. Six more exercise ordinary or rejected inputs. The check compares every byte in the 5,120-byte drawing area plus call and return frames, stack, registers and glyph count. The ordinary stock and wide controls match to the master clock. Translated draws differ by up to 494 master clocks at the final probe. The unsupported row probe differs by 1,882. These checks do not establish cycle identity or hardware coverage.

Other skill orders and widths remain open. Specifically check Shadow Weave on a five-cell panel, Id Break in fourth position, and the other sword attacks visible alongside Knee Split. The four labels do not add story records.

## Rechecking

Run `python3 -B -m unittest tests.test_caraway_commands tests.test_cumin_walk tests.test_cumin_progress` against the private recordings. To generate fresh evidence, use a fresh output directory for `tools.caraway_replay.capture` and `shortcuts` and its `mesen` subdirectory for `tools.caraway_clock.record`. The capture routines refuse to overwrite inputs. Run `python3 -B -m tools.caraway_check` to verify and render the canonical joined directory.
