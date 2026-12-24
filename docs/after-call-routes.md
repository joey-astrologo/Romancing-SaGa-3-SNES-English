# Earlier dialogue after a call

Earlier checks covered lines 46173, 79321, 79348 and 82273 of the original 20 passages after a call. The [gallery](../work/after-call-review.html) covers the remaining 16. In two rounds of 19 Mesen replays, all 16 English windows closed on the Japanese frames with the recorded inputs.

## Robin

Both routes start at `636` and follow the game's transition into `637`. The English trials replace one event at a time. The retained ID is `B4C` throughout these five replies. Four English lines take one to three extra frames to draw. On line 80215 the wait begins with `2B 10`, then the input prompt follows 35 frames later.

| Event | Steam line | First draw | Japanese wait | English wait | Close |
|---|---:|---:|---:|---:|---:|
| `636` | 79835 | 8988 | 9010 | 9013 | 9162 |
| `636` | 79912 | 9742 | 9752 | 9753 | 9882 |
| `636` | 79928 | 10140 | 10154 | 10155 | 10242 |
| `636` | 80126 | 13507 | 13516 | 13516 | 13662 |
| `637` | 80215 | 14719 | 14733 | 14735 | 14922 |

## Six lines found in saved captures

The [route checker](../tools/after_call_routes.py) uses the complete event copies from the longer-dialogue batch. It compares Japanese and English recordings independently against the following checkpoints. The retained ID belongs to the most recently selected event even after the caller's address and upper bound have been restored.

| Event | Steam line | Retained ID | First draw | Pause | Close | Captured page |
|---|---:|---|---:|---:|---:|---:|
| `54E` | 66266 | `552` | 8268 | 8274 | 8442 | 3 |
| `54E` | 66272 | `552` | 8460 | 8473 | 8622 | 4 |
| `54E` | 66282 | `552` | 8641 | 8653 | 8802 | 5 |
| `54E` | 66483 | `552` | 13134 | 13141 | 13302 | 28 |
| `554` | 66879 | `BE5` | 9348 | 9360 | 9522 | 10 |
| `A22` | 44431 | `B4B` | 8005 | 8012 | 8032 | 1 |

Set flag `33` to `C` for `54E` to continue past the alternate branch to `553`. The other two use the room fixture's default flags. The older short `554` capture stops on frame 9353 during the reply. The longer capture includes the pause, all video tiles, the controller dismissal and the close. Record through at least frame 9522.

All six lines passed a paired check against the saved full-length recordings, including 108 English tiles per window and every visible letter. On lines 66266, 66272 and 66879 part of the empty margin extends past the room viewport. The letters fit. Check positioning on the original maps before release.

The [unit tests](../tests/test_after_call_routes.py) check the original call boundaries and reject missing or duplicate returns, changed saved addresses, incorrect active limits, event IDs and stack depth.

## Five routes that needed new recordings

The earlier paired captures lacked these Japanese speech entries. These inputs describe the test setup. A normal playthrough may reach the same passages with different flags.

| Event | Steam line | Japanese entry | Setup and capture point |
|---|---:|---|---|
| `057` | 74999 | `FA:1F11` | Set `CE` to zero to bypass the transfers to `058` through `05A`. Watch the return from `BB6`. |
| `510` | 64550 | `FB:5E5B` | Set `CE` to one before `51D`. Allow time for the intervening events and the return from `511`. |
| `5F4` | 77735 | `FB:A516` | Set `9A` and `9D` to zero and `97` to eight to reach the call to `5FF`. The longer trace shows this line at frames 8746 and 9843. The check ends at 8814 after the first close at 8802. |
| `6E6` | 39447 | `FB:E057` | Check the wide window after `B42` and `B45`. The default route takes the `4F 0B` exit at `FC:C895`. Use the combat flag below. |
| `A16` | 31616 | `FC:8C93` | Use the same combat flag for the comparison at `FC:8C5D`. Capture during the timed `2B 18` after `B47`. This line has no controller pause. |

For `6E6` and `A16` the fixture sets flag `72` to zero in `B41` at `FC:C807` to simulate the post-battle result. In `A16`, the 51-frame wait closes automatically at frame 10010. The first row is above the camera in both languages. The gallery includes the full text from video memory. In `510` only the margin extends beyond the camera.

## A window command after 4F 08

At `FB:A512` in `5F4`, the Rev 1 handler at `C0:2627` reads a single argument, `F0`. The decoder previously consumed the next byte, `28`, which opens window zero. The [tests](../tests/test_after_call_check.py) also check the second occurrence at `FB:BDEE` in `637`, where `19 87` starts the next instruction. Correcting the decoder changed the recorded window for line 77735. All 48 compiled event copies stayed identical.

Run the [paired replay suite](../tools/after_call_check.py) to collect fresh recordings for all sixteen passages. The fixture starts events through a room interaction. Natural travel, quest progression and original hardware still require separate checks.
