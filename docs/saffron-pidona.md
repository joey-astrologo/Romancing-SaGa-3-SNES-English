# Thomas arrives in Pidona

[Paired emulator captures](../work/saffron-pidona/index.html) show the dock, the family home and the return to the street. This study covers event 4C9 immediately before the already translated 4CC. Event B5E occurs earlier in Sinon.

The source check in `tools.thomas_pidona.source` matches the Japanese text against the native event bytes and guards the extracted Steam records. The script uses the Steam words and punctuation, wraps them into the original three-row windows, and keeps the two original substitutions for Thomas. The player called Thomas “Luna” on this controller route.

| Steam | Japanese source PC | English dialogue with the default hero name | Evidence |
| --- | --- | --- | --- |
| 58118 | 3B475A | Excuse me... Master Thomas, I presume? | First pause at the dock |
| 58118 | same | We've been waiting for your arrival. Come, come. | Second pause at the dock |
| 58167 | 3B47D3 | Thomas, my boy. How good of you to visit. | House arrival |
| 58178 | 3B47F1 | Welcome to Pidona! | Assisted party count test |

## Branches and controls

Two full Snes9x recordings start at power-on, follow the same 137,415 frames of Thomas inputs and reach 531. There are no RAM edits on this route. Each of 18,065 samples from tick 119350 onward agrees on event ID, map, hero position, event depth, random counter, clock, party data and input. Active text cursors, name buffer timing and display scratch bytes can differ as the messages draw. All six comparison screenshots outside the translated text match exactly.

The recorded name has five blank pixels after “Master” and a comma immediately following the name. Assisted replays from the control's checkpoint additionally supply the Japanese Thomas bytes, I, W, WW and WWWWWWWW at tick 121750. All six cases match the expected Bold ink exactly on all nine rows, with the same five-pixel gap. One- and two-letter keyboard names use two draws to retain the last pixels of the shifted name and comma.

| Window | Japanese wait ticks | English wait ticks | First tick out of wait |
| --- | --- | --- | --- |
| Dock question | 121833–121860 | 121842–121860 | 121861 |
| Dock invitation | 121882–121890 | 121887–121890 | 121891 |
| House greeting | 122940–122970 | 122948–122970 | 122971 |
| Extra welcome, assisted | 122986–123000 | 122986–123000 | 123001 |

The native `41 00 19 F3` and `45 00 01 04 CC` sequence tests party count at 7E:F319. The solo route goes straight to 4CC at tick 122974. For the extra welcome, the two diagnostic replays set **only the count** to two at tick 122968. Both reach 58178 then enter 4CC at tick 123004. This confirms the alternate text and transfer. It does not demonstrate a route recruiting a second character before the arrival.

## Timing regression

An earlier English experiment carried the house greeting's trailing newline into the solo branch. The third row made the window scroll, delaying 4CC by two ticks. The later 531 route still succeeded, but street pedestrians differed. The corrected script places the newline only on the path displaying “Welcome to Pidona!” and uses one native skip for the ordinary transfer. Two native one-tick skips before 58167's pause restore the observed CPU timing. The original controller presses still work. The game retains the original party test, destinations and waits.

Three additional replays resume the same control state before the event. The earlier English experiment reproduces the first difference in 7E:D800–EEFF at tick 131137. The corrected trial matches that entire region for all 14,318 ticks from 123097 through 137414. The restored timing is specific to this observed route. Arbitrary player schedules are untested.

## Storage and reproduction

The standalone parent is the clean Anise reader `d1104c962a63f461bef0598c8a0b4dd0806dca080640fcc3dfa5d63bc9734822`. Use **`timed=True`** for the corrected study `41036016a87eba957139b271e86b9936590bf752cef154e28d6557fe82ef72f5`. The previous `f4a117a1` trial remains available with the original API for regression comparisons.

The 4C9 directory points to 53:25B0 with limit 53:2783. There are 46 new marked blocks in the reserved bitmap at 54:04B6–04FF. The Mesen sweep checks 3,072 directory slots and 229,379 marker inputs, including 3,102 active positions in bank 53 and 391 in bank 55. The name and punctuation readers use 5D:19B0–1C9F and 5D:1CB0–1D3F. A possible reference to 5D:1CA3 leaves the intervening 16 bytes untouched. The separate `joined` helper expects the original Saffron welcome and victory chain. It protects 53:35C0–36FF and 5E:4200–46FF, redirecting three fallback jumps in bank 5D. Downstream integrations with a different hook order need independent timing checks.

Run the following locally for a fresh evidence directory.

```python
from tools import saffron_pidona as p
root = p.ROOT / "repeat"
p.record(root)
print(p.verify(root))
print(p.verify_movement(root))
print(p.verify_probes(root, timed=True))
print(p.gallery(root))
```

The existing local captures are checked by `python3 -B -m unittest tests.test_saffron_pidona`.
