# The companion choice at Loanne

[Private comparison](../work/loanne-gate/party/index.html) · [Measurements](../work/loanne-gate/party/results.json)

Event 494 handles multiple parties. The separate trial here follows [the protagonist refusal](loanne-gate.md) on the isolated `2c4ae3a1` image. The combined Dogwood gate candidate `ab737b80` leaves 494 in Japanese.

The Japanese speech and options match one continuous SFC span beginning at FB:340B. The speaker and both choices are literal in both sources. Steam spells Katarina out in the choice and the original likewise uses four kana glyphs.

| Steam | English |
| --- | --- |
| 50728 | I am not to enter Loanne. Let us part ways here. |
| 50735 | Part ways with Katarina. |
| 50737 | Do not enter Loanne. |

The initial sentence and the first choice each occupy nine cells. Both advance the row automatically. Adding an explicit line break at either boundary introduced an empty row, so the trial uses automatic wrapping. It preserves the two menu row controls. Nine skip instructions before the speech wait and two before selection keep the Japanese dispatch schedule. Every pixel in the 1,021-pixel speech and the 1,051-pixel choice, including which row pulses red, matches the Bold masks.

## What was verified

The Snes9x runs start at power on with Katarina. All 17 screenshots and the player's field activity agree through frame 18,940. The player sees the same translated 496 refusal and never sees the companion choice.

Five pairs of **assisted** replays resume at 18,600. The harness sets the low nibble of 7E:F485 temporarily at 18,604 and restores the original C at 18,779. The other party data still describes the player character. These checks prove menu presentation, dispatch and early outcomes. Actual companion recruitment and removal from a saved party remain untested.

| Flag | Input | Matched result |
| --- | --- | --- |
| 0 | None | The script becomes inactive at 18,777 without displaying dialogue. |
| A or B | Accept the first choice | 495 at 19,096, then B35 and B3A |
| B | Down and accept | 43D at 19,113 and a return to the map |
| B | Down, Up and accept | 495 at 19,096, then B35 and B3A |

In every choice run A advances the speech at 18,900 and clears the next wait at 18,940. The menu waits from 18,966 through 19,090. Down is sampled at 19,032 and Up at 19,060 where used. All activities, actor positions, party digests, RNG samples, subsequent scenes and final screenshots agree with Japanese. Script pointers and full WRAM digests differ after relocation. The inactive cursor can retain the new bank until the next event loads.

The trial SHA-256 is `dcdf4240bff3fe22edd6fae9fa0ea14988f26a30e7f0670ebd073d79ceb5fbf0`. It uses 53:6430–6546, 33 additional markers and the 494 directory slot. The 495 party command is untouched. All 3,072 selector and 229,379 dispatch probes pass in Mesen.

```sh
python3 -B - <<'PY'
from tools import loanne_party as party
directory = party.ROOT.parent / "party-repeat"
party.record(directory)
print(party.write(directory))
PY
python3 -B -m unittest discover -s tests -p test_loanne_party.py
```
