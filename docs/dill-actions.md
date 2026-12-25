# Three spoken skills in Loanne

[Combined comparison](../work/dill/aligned/combat/index.html) · [Combined evidence](../work/dill/aligned/combat/results.json) · [Standalone comparison](../work/dill-actions/study/index.html) · [Tests](../tests/test_dill_actions.py)

The controller replay from reset reaches all three skills on Khalid’s route. Demilune appears in the street and again in the palace. The other two skills appear during the palace fight. The four placements use the existing speech bubbles and the exact skill names from the supplied Steam archive. All leave three clear pixels before the exclamation mark. The margins below include that mark and measure the flat part of the bubble.

| Caster and scene | SFC text | Steam name and skill ID | Source | Actor / origin | Left / right | Casts |
| --- | --- | --- | --- | --- | --- | ---: |
| Khalid in the street | デミルーン | Demilune · 30 | FD:28EC | 153D / 0912 | 26 / 27 | 1 |
| Khalid in the palace | デミルーン | Demilune · 30 | FD:28EC | 153D / 0D12 | 26 / 27 | 4 |
| Katarina in the palace | ウェイクアップ | Alarm · 104 | FD:2BD0 | 155B / 1310 | 48 / 49 | 1 |
| Mikhail in the palace | アクセルスナイパー | Lightspeed · 94 | FD:2B6C | 154C / 070E | 42 / 42 | 7 |

## How the evidence was checked

- Snes9x ran from reset through frame 76,480 on both cartridges. All 68,481 battle samples agree on actor, RNG, width and status. The source, draw coordinates or return stack differ during one sampled interrupt per cast. Both CPU snapshots surrounding every cast agree. The 24,851 field records match for party, event, movement and controls, including the exit to event B69.
- The [verifier](../tools/dill_actions.py) compares 7,849 full work RAM and video samples. It rebuilds every changed picture from the Japanese control and the expected Bold masks, including the original exclamation shape. All 428 differences fit precisely inside the four bubble interiors. Each palace Demilune appears one tile row at a time. The first picture shows only the upper eight pixels on **both** sides. The guard checks the lower half against the control until it draws on the next frame.
- The 3,217 full-memory differences are confined to drawing scratch, the return stack and the four speech regions. The verifier pins the exact offsets and values of those differences and checks the separately compressed boss records. The video callback samples memory slightly earlier than the end of the emulator step. Nine boss samples catch a write in progress. The addresses and values between those two sampling points agree on the control and trial.
- The reunion trace covers 11,734 samples on each side. It exactly reproduces the opening segment of the longer palace replay. Only the full work RAM hash differs, on the 437 samples from frames 59,460 through 59,896 while the Demilune drawing data remains in memory.
- Of the 54 named campaign pictures, only `strike.png` at frame 66,281 changes. Each version must be pixel-identical to its own Demilune frame. All 63 recorded campaign files on each side match the corresponding focused battle replay.
- The independent Mesen checks cover Wind Dart, Water of Life, Libation and Ray of Hope for 10,026 frames in total. These use an assisted spell list. The battle, clock, layer and announcement records agree with Sage. Some moving background pixels in the command captures vary, so the command tests check the lettering, cost and cursor directly.

## Spell regression

The [combined gallery](../work/dill/aligned/spells/index.html) covers all 42 spell names, including the fourteen previously centered titles. The [spell verifier](../tools/dill_spells.py) checks 116 command cases and five additional actor or row cases. Their 1,663 selected files agree with aligned Sage, including all 80 brightness logs. The same 80 logs also agree with aligned Thyme. The gallery's 415 horizontal timing offsets refer to the earlier Beech comparison. All fall within vertical blank and the largest difference is 34 master clocks.

The ordinary Squall command matches the earlier full-frame cursor control on frames 10,593 and 10,594. The test compares the entire command frame against that control and runs the usual letter, punctuation and battle checks. Use `tools.dill_spells.verify()` to recheck the private evidence and `tools.dill_spells.gallery()` to refresh the gallery. Run `PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_dill_spells.py'` for the three focused tests.

## Cartridge boundaries

The [assembly](../asm/dill_actions.asm) reuses the saved registers on the existing speech fallback at EA:0FC1–0FC8. A rejected source, bank, actor, origin, width or return address keeps the original Brook reader. The name checks precede the native punctuation call. The two Demilune positions share a single graphic. The final Lightspeed tile touches the curved paper, so its last nine punctuation pixels are cleared with the original edge bits preserved. The original spell, command, damage and randomization code remains in place.

An early trial handled only the street Demilune position. Reaching the palace on that trial changed later CPU timing and left the repeated palace calls in Japanese. The final reader handles both recorded positions and uses a separate measured delay for each one. It also keeps a short path for unrelated spell records.

The only new storage is within 5E:F900–FEFF. The source must match its lower mirror and the original Japanese image. The builder rejects direct references to the new starts, long calls or jumps into this region, and new pointer patterns relative to Sage. Preexisting occurrences inside native data and compressed or text records are unchanged. The branch tests step the assembled guard across all 65,536 possible source offsets for the street position and exercise each recorded match and several wrong actors, sizes and callers. Unobserved positions may still show Japanese. These checks do not establish timing for every possible unrecorded battle.

| Comparison | SHA-256 |
| --- | --- |
| Aligned Sage | `ab79bde180049ab0ec4b70f2520f5a80ca83e8a42b8c61bfcc824d38cf5af3e1` |
| Spoken skills alone | `f0a1a9990e5f9d4dad492fd93a9b98853356d3ca0d99510ae10d28d67bfb65e1` |
| Combined control | `c79b78e3f68c392f09bab548baa09a3ce28e0ef90ef009a8ccf485e9bb726b66` |
| Combined Dill | `b617e79188f75248a37869d1c00f36dce4f2fa5a68955dd31717ffaa24585743` |

The [earlier comparison](../work/dill/wide/combat/index.html) of `13858d65` and `5ea789a9` remains available alongside its [spell gallery](../work/dill/wide/spells/index.html). The battle tests retain that pair as a separate regression case.

## Recheck

Run `PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_dill_actions.py'`. The private captures and installed emulator cores remain local. The comparison can be rechecked offline with the existing captures.

```python
from tools import dill as d, dill_actions as a

base = a.parent()
a.verify(a.STUDY, base, a.apply(base))
a.spell_check()

root = d.FINAL / "combat"
before, after = d.read("no_battle"), d.read()
report = a.verify(root, before, after)
a.palace(d.FINAL, root, before, after, proof=report)
a.reunion(d.FINAL)
```

For a fresh pair in an empty directory, run `a.replay(root, before, after)` and then `a.verify(root, before, after, write=True)`. Use `a.spell_replay(root)` and `a.spell_check(root)` for the independent four-spell check on the standalone image.
