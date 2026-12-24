# Godwin’s forces and the optional Sitrep

[Compare the screens](../work/army-sitrep/paired/index.html) · [Recorded checks](../work/army-sitrep/paired/results.json) · [Replay](../tools/army_sitrep.py) · [Assembly](../asm/army_sitrep.asm) · [Tests](../tests/test_army_sitrep.py)

**Private experiment only.** The timed translation of 85D preserves every visible frame of the standard Godwin battle in Khalid’s opening. A second controller schedule changes soldier positions, so the report stays out of the combined build. [The earlier Loanne trial](army-next.md) leaves this report Japanese.

| Image | SHA-256 |
|---|---|
| Ash | `5b6124b1efe134b500d01a51476518e237893cacf37fcdb16fba8bd63908170f` |
| Timed page | `b7ec589fa7a434738156acef33fede8bb3cbf4388c5b1c1e87861c49dd02f78d` |
| Manual page | `1251403933e9928928e8f59694cd34872f2edd5d5b7a417ed557fae82b087588` |

## One button press

The source check uses the same unique Japanese match as the earlier 85D experiment. The report has no live names. The text of Steam line 62067 is unchanged.

> Baron Godwin's vassals are our foes this fine day.
>
> The enemy has 4,000 men. We also have 4,000 men. It may be a balanced fight, but I know that we will secure victory!

The joined text measures 898 pixels before wrapping. Four 208-pixel rows cannot contain it. The timed version keeps the Steam break following “day.” The native `2B 78` command gives players about four seconds to read the first two rows, then the next four rows scroll in automatically. Players can see those first two lines during part of the scroll. The waiting time is fixed. A player who needs more time on the first two rows could miss them. The alternative manual version uses `2C` for that page and needs an additional press.

Both variants change the first glyph at FC:3286 to `4F 5C`. The handler only enters the new report for bank FC, selector 3287, end 32C7, event 85D and depth zero. The native conditional jump to 85C is before that point. The normal combat entry and earlier Radom and Loanne selectors are retained. The timed text occupies 53:3000–3118 inclusive. The 59 new markers use the existing bank 53 bitmap. The transfer at 53:3800–38FF includes a local jump through 53:3880. Two NOPs in the timed version and thirteen in the manual trial adjust instruction timing during the report transfer. Neither patch reads or writes troop data, field timers or random numbers. The Mesen fixture checks 816 transfers and fallbacks. A second probe covers 229,379 possible dispatches including 1,345 active bank 53 markers.

## Standard route from power-on

Both recordings use the established Khalid campaign buttons through Radom, the optional second report, the defensive order, the charge and the arrival in Loanne. There are no save-state restores or game-state edits on this route. The last press before the report starts at 39,480. Both versions accept the same A press starting at 39,918 to close it.

| Observation | Result |
|---|---|
| First English page | Wait reached at 39,510. All 1,139 ink pixels match at 39,523 |
| Second English page | Complete at 39,802. All 2,746 ink pixels match at 39,914 |
| Field trace | 49,130 samples. Only the report cursor and limit differ, during 39,489–40,043 |
| Battle and approach to the Loanne speaker | Every 256 × 224 frame from 40,376 through 50,276 matches, 9,901 frames total |
| Other screenshots | All 15 match byte for byte. Both return to field control at 50,997 |

The combat video check hashes the visible 16-bit pixels on every frame. A separate 128 KiB memory comparison excludes five recorded bytes. During frames 40,383–49,958 the only differences are 7E:00D6 and 00D9, which change during report scrolling, and 7E:E460, E46A and E474, three cycling field timers that stop during the battle. The verifier requires their precise values throughout that interval. Ten frames outside that interval differ after those exclusions, at 40,379–40,382 and 49,960–49,965. Their visible video agrees. The complete memory states are therefore distinct.

## Alternate buttons from a shared checkpoint

These tests restore one Snes9x checkpoint taken immediately before frame 39,480 on Ash. No troop or timing bytes are injected. Each row compares the same five-frame input on the candidate and the control. The table gives the first differing frame in 7E:F30D. A match requires the sampled word at 7E:0361 and the digest of all of bank 7F to agree too. The checks run until the defense command at frame 43,000.

| Additional A starts | Timed page | Manual page |
|---|---|---|
| None | Matches | 40,401. The report still needs a second press |
| 39,514 | Matches | 42,604 |
| 39,525 | 42,604 | Matches |
| 39,526 | 42,604 | 42,636 |

For the two failing timed cases the first observed bank 7F difference is at 40,417. The word at 7E:0361 differs at 40,443. [Ash](../work/army-sitrep/paired/edges/control/defense-39525.png) and the [timed version](../work/army-sitrep/paired/edges/trial/defense-39525.png) show different troop positions under the menu after the 39,525 press. In separate exploratory trials, changing the duration of the wait and adding command padding could recover individual schedules. Restoring an entire Ash work RAM snapshot after the earlier manual report still left the divergence in place. The evidence points to differences in execution timing. The exact cause remains open.

## Reproduce

Use `python3 -B -m unittest discover -s tests -p 'test_army*.py'`. To recheck the saved recordings locally, run the following from the project root.

```python
from tools import army_sitrep as s

base = s.SOURCE.read_bytes()
trial = s.build(base)
report = s.verify(s.ROOT / "paired", base, trial)
```

For a new recording use `s.replay(folder, base, trial)` followed by `s.write(folder, base, trial)`. A successful verification includes reproducing the adverse schedules. It does not establish equivalence for arbitrary controller inputs, other protagonists or other emulators.
