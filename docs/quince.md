# Quince · storage for ordinary dialogue

[Help page comparison](../work/quince/final/index.html) · [Recorded checks](../work/quince/final/results.json) · [Builder](../tools/quince.py)

Quince adds a separate marker map within the existing 8 MiB image. Primrose is the fixed parent. The proof relocates three Help entries already translated in Primrose. It adds zero records to the progress count. Its empty image and demonstration image stay in the private work directory.

| Region | Use |
| --- | --- |
| 4D:5800 through 4D:FFFF | Candidate field space, one bit per byte consumed. End pointers must fit in the same bank. |
| 51:A120 through 51:B61F | The 5,376-byte marker map. Bit zero covers the first byte in each group of eight. |
| 54:2000 through 54:2087, 54:20A0 through 54:20D7 | Dispatcher and new reader. The possible reference at 54:2092 retains the original bytes on both sides. |

The allocator checks the parent against the original mirror and excludes locations around possible long-address instructions in both images. That leaves 41,504 candidate bytes in separate runs. The scan cannot rule out computed pointers. Check every allocation with its caller, any branch targets and a gameplay replay. Keep each script within a free run. Guard the selector and the corresponding bitmap bytes before writing. Retain earlier markers if replacing a selector that pointed into a prior pool. Existing live-name and special substitution hooks require their own review before using 4D.

## Timing repair

One older event still uses EF. Script 5F4 occupies EF:892C through EF:899D. The initial reader took 54 extra master clocks on that path. A second attempt still took two extra clocks for ordinary text. The final reader copies the old EF mask check and exit into bank 54 so that the extra comparison takes the same time as the previous jump. The controller routes use the final reader. The first trial is retained only to reproduce isolated development recordings.

Mesen ran all 256 bank numbers at eight addresses and four modes, all 114 addresses of 5F4 in those four modes, and every possible cursor in 4D. Each of the three comparisons contains 74,184 samples. All selectors in use on Primrose keep their hit or miss and timing within the 40 master clocks of one memory refresh. Unused odd banks below 53 that reach this path have an extra comparison. The proof also checks the stack, X, Y and register widths at exit. These are instrumented calls with the rendering continuations replaced by a loop.

An empty map routes no 4D bytes to English. A full map routes exactly 43,008. The relocated Help map routes 165. The original 3,072 selectors, 473,605 marker checks and 12,288 bank 55 checks still match with the reader installed. The separate full-game recordings cover 87,180 controller frames from boot on the empty-map trial and 27,720 frames on the assisted Help trial. All 84 Help screenshots agree pixel for pixel with Primrose. The comparison checks script addresses after relocation, the party, the clock, the random cursor, treasury, inputs, both waits and return. Full memory differs during the relocated script.

Run the checks against the retained private evidence with the following commands.

```sh
python3 -B -m tools.quince_check
python3 -B -m unittest tests.test_quince
```
