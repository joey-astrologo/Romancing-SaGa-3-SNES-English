# Yew · private 8 MiB playtest

[Comparison gallery](../work/yew/index.html) · [Cartridge](../work/yew-hardware/RS3-Yew-ExHiROM.sfc) · [Measured results](../work/yew/results.json) · [Rebuild](../tools/yew.py) · [Tests](../tests/test_yew.py)

Yew SHA-256 is `f98767d2510cf071ef2e0f91800794ebf22fa073b79fd8ddf8cc0aac07d1e05c`. It builds on [Ash](ash.md) and uses the approved Bold type. The standard 4 MiB ROM and Japanese v1.1 IPS in latest-build remain [Juniper](preview-juniper.md). This is an incomplete translation for private testing. Physical validation is pending.

## What's in this trial

* [Thomas's spell commands](yew-actions.md) include Wind Dart, Air Slash, Libation, Squall and Water of Life. The comparison covers five first turns, 14,000 paired samples and the three-pixel gap before each exclamation mark. Squall uses ordinary controller input. Four casts substitute a temporary command. Coverage is limited to the tested actor, position and layouts. Some moving forest backgrounds are one animation pose apart.
* [Battle items](ash-items.md) include Balm, Quality Balm, Supreme Balm, Panacea, Depetrifier, Faerie Stone, Celestial Dust and Everfrost Crystal. Gwayne checks cover 988 files and 33 panels. Eight assisted forest tests check 54,517 samples and 104 screenshot pairs. All eight complete histories and images match the preceding English item cartridge through the end of the idle observation.
* [Seven Inventory attributes](yew-digits.md) now use ten-pixel spacing. With four assisted item setups the tests compare 10,564 state samples, 316 party and bag snapshots, 80 refreshes and 2,412 pairs of screen blanking changes. An early experiment showed a black edge during recovery. The combined version finishes its uploads before visible drawing resumes.
* Julian and Khalid’s opening forest routes match 40,180 samples and 22 supply changes. Both army battles match all 18,347 recorded work RAM hashes. The [optional second Sitrep](army-sitrep.md) stays Japanese because an early A press can change troop positions with either English prototype.

## Ellen’s transitions

All six camp runs match the recorded input, party composition, items, story flags, random cursor and destinations. The [transition check](../tools/yew_ellen.py) confines two timing differences to their exact frames and ROM. Every other party byte and event sample remains under the original comparison. Repeating the two routes from power-on reproduced the traces, controller data and memory recordings.

| Keyboard name | Observation | Checks |
| --- | --- | --- |
| Eight W’s | The clock differs by one or two ticks at 26,589–26,620. Ellen’s thought bubble begins two frames later. | 39 differing script samples. Both reach the same wait and advance after 26,700. Of 401 video frames, 72 differ in the opening, lettering or field animation. The settled message matches. |
| Luna | 7E:F30E changes from 5B to 51 one frame earlier at 29,204. | The screen is black at that moment. All 301 displayed frames and the complete event trace match. |

The spell-only control reproduces the Luna transition. Adding the items reproduces the second difference. The game’s data and controller stream were left unmodified on both routes. The Japanese thought bubble is part of the untranslated forest sequence. The [four name joins](../work/yew/trial/camp/index.html) retain the five-pixel spacing on all 64 assisted checks. The [two letter spacings in Monika](../work/ash/base/lettering.html) still need a visual choice.

## Later encounters

[Exit timing report](../work/ash-roam/index.html) · [Source and repetition checks](../tools/ash_exit_report.py)

The comparison isolates the English battle items on the preceding spell cartridge. Across 128 paired tests the next fight occurred earlier 50 times, later 36 times, on the same frame 25 times and outside both recording windows 17 times. The original and translated games use the same randomization code. Tests preserve the first fight, equipment, actor data, inventory and controller schedule. Later movement can vary under the approved rule.

Varying only the last B press over 120 timings yielded 66 contacts before and 79 after for Panacea, 66 and 70 for Depetrifier. Varying both B presses over a separate grid of 120 timings yielded 72 and 71 for Panacea, 72 and 77 for Depetrifier. These observations share initial states and overlap. They cannot establish a game-wide rate. Continue checking Depetrifier on other maps and starting states. No seed, damage, encounter timer or movement rule was adjusted.

## Hardware and reproduction

Use a fresh save under the Yew filename. Keep the old files separate. On FXPak Pro, check typing and deleting a name, backing out to both gender lists, leaving the forest, Thomas's spell menu, the inventory recipient screen and the save preview. Power off and continue the test save. Note the protagonist, name and original build if importing a backup later. The reported cold restart on aligned Rowan is documented in the [hardware log](hardware-rowan.md).

The three emulator cores passed 12 cold boots, nine writes, 27 reloads, 171 save screen checks, six multi-file restarts and six imports. The routing tests exercise 3,072 event slots and 473,605 cursor positions. The build checks both possible orders for the newest overlays and reconstructs the earlier cartridge. Use the private inputs and recorded controls. A fresh capture needs an unused destination.

```sh
python3 -B -m tools.yew --recheck work/yew --stage
python3 -B -m tools.yew --capture work/yew-repeat
PYTHONPATH=.:tests python3 -B -m unittest test_yew test_yew_actions test_yew_digits test_ash_items test_ash_roam
```
