# Khalid and Ellen in Loanne

[Compare all eight Steam records and seven edited names](../work/chervil-scene/safe/index.html) · [Compare the window treatments](../work/chervil-scene/windows.html) · [Recorded results](../work/chervil-scene/safe/results.json)

The private study starts with Chervil `bc550644c07ea8c2d238f7a6ce4f03cc85aa65d366baf1e1ede44e8388c9c30c`. The tested B layout produces `fd6f4e9c1920095dd62f20ade88b24212072bfd50964f02d357f897308994ed9`. It clears the current speaker’s box at each pause. The other speaker remains visible. A retains the original rolling rows, so part of an earlier sentence can remain above the next one. The separate A layout is available through `build(base, clear=False)`. Only B has the full paired tests.

## Where the conversation happens

The original power-on replay ends on the street by Loanne Palace. The study records that replay again and compares all 54 pictures, serialized states, battle logs and route traces. It restores each cartridge’s own audience checkpoint at tick 71902 and matches the overlapping traces through 76479. No flags or party data are injected on the walk.

Walk south, turn west below the pub sign, enter the right-hand door and talk to Ellen on the upper side of the left table. The controller reaches map 05A at 76747. At 77011 event 477 tests four leads. Its `33 34 CC 04 81` branch enters 481 at 77014. The other 04 81 byte pairs in the native script search are inside 041’s movement instructions and 73B’s flag operation. The caller and its alternative branches remain intact.

Sarah leaves before the first question. **Ellen joins automatically** when her reply ends. There is no menu after the final line. B39, B3A and B3B handle the recruitment. The two-member party regains control at 79283 and returns to map 04B at 79652.

## Source and layout

All eight `leleh00` Japanese entries re-encode exactly at the following native addresses. The English checks preserve the Steam wording, pauses and punctuation, allowing row breaks. The two additional waits come from the middle of the second and third records.

| Steam line | SFC address | Speaker | Subject | English waits |
| --- | --- | --- | --- | ---: |
| 49868 | FB:2C05 | Khalid | Sarah’s departure | 1 |
| 49875 | FB:2C17 | Ellen | Tom and Pidona | 2 |
| 49885 | FB:2C3F | Khalid | Sarah’s independence | 2 |
| 49890 | FB:2C5B | Ellen | Julian and Monika | 2 |
| 49910 | FB:2C99 | Khalid | Ellen’s own path | 2 |
| 49920 | FB:2CC8 | Ellen | Khalid’s plans | 3 |
| 49937 | FB:2CFD | Khalid | North | 1 |
| 49943 | FB:2D12 | Ellen | Joining him | 1 |

Khalid speaks in the original three-row lower window. Ellen uses the four-row upper window. Six live references remain, in order Sarah, Pidona, Julian, Monika, Ellen and the player. Steam uses a pronoun for the second mention of Sarah, writes “guard” directly and omits a repeated player name. The translation follows those choices. Pidona, Monika and Ellen follow five-pixel spaces. Khalid’s name gets the last line of the sentence, leaving room for eight wide letters and the period.

The seven additional name tests restore the table approach, substitute valid keyboard spellings in the player name only and check the scene through recruitment. I, W, Li, WW, Luna, Khalid and WWWWWWWW all use a single member call. A separate [negative control](../work/chervil-scene/period-probe/name.png) omits the period after I when the keyboard hook is disabled. [The tested version](../work/chervil-scene/safe/trial/I/name.png) restores it. Across the paired checks there are 112 pub screenshots and 82 pixel comparisons of individual windows, including inactive text.

## Timing and outcome

The controlled comparison spaces the original 12 presses 180 ticks apart. The English run uses 14 presses with gaps of 150 or 165 ticks. Both use the same first and last presses. Every sample in the 7,928-tick comparison matches on script identity, map, position, activity, RNG sample, player spelling and the digest of all 1,280 bytes from F000 through F4FF. The text cursor and drawing buffers change. The seven keyboard pairs have the same gameplay checks.

On the deliberately slow route each press interval grows by 60 ticks. The two additional Steam pauses therefore add 120 ticks to English. The only difference in the compared party and flag snapshots is two seconds on the in-game clock at F30C. The normal matched run also shows 58 slightly brighter fireplace and shelf pixels after the boxes close. The delayed comparison has 62 differences in those same decorations. The pictures outside the pub are byte-identical on the matched route.

## Storage and dispatch

Event 481 occupies 53:A2C8 through 53:A6B8 followed by a terminator at A6B9. The marker limit at 5D:1006 advances to A6B9, with 194 new markers in the unused tail of the 4D9 bitmap at 5D:11D9–127F. The old 4D9 name limit remains A2C1. The new reader and name data fit in 6A:A930–B4AF. Both gaps and the script and reader storage are checked against the parent and original mirrors. The selector sweep checks all 3,072 slots, and 229,379 dispatch bytes are compared against Chervil.

The non-40D branch at 67:CB26 already has D51B in the accumulator. The new comparison at 67:CBA0 skips the redundant load at 67:E080 when that ID differs from 481. Similarly the non-84B limit check at 5D:60C7 has D520 loaded, so 5D:60E5 can skip the load at 5D:7AE0. Each immediate comparison plus untaken branch takes five slow cycles. Other callers still enter their original guards. Both entry points are downstream of the existing bank and stack-depth checks. The probes exercise these two local continuations directly.

Mesen checked 3,071 prior IDs on each path and 14 positive calls through the existing guards. All 6,156 retained samples agree on continuation address, CPU flags, registers, stack pointer and elapsed master clocks. Six new default name calls and one keyboard period reach their renderers. Another 38 malformed combinations fall back with the original continuation, registers, stack and flags. Their rejection times can differ because they exercise the additional 481 checks. A negative test also catches attempts to reserve either gap or alter its branch.

## Reproduction

Run `python3 -B -m unittest tests.test_chervil_scene` for source, guard and recording checks. Generate fresh evidence using an unused directory with the existing Chervil reference recordings available.

```python
from tools import chervil_scene as scene, chervil_scene_check as check

base = scene.c.read()
trial = scene.build(base)
folder = scene.ROOT / 'fresh'
check.record(folder, base, trial)
report = check.verify(folder, base, trial)
check.gallery(folder, report)
```

If the visits are stored separately, pass their directory as `continuation=` to both `verify` and `gallery`. The power-on, CPU and routing records stay in the original folder.
