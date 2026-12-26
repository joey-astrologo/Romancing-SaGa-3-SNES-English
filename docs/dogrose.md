# Sarah’s Wrapper encounters

The private [before and after gallery](../work/dogrose/balanced/index.html) shows nine pairs at matched frames. Sarah’s existing controller route reaches both encounters and cycles through five party members in targeting mode. The parent is Anemone `b23a108e`. The isolated result is `d5ecb84e0f302b35e9be4568e739f77e5fed4d106a1e4ed65614a9c407e66a6f`.

## What changes

The two source checks compare the native bytes, decoded Japanese, and both languages of the local Steam archive. Enemy slot 144 is ラッパー at FD:0F00, **Wrapper**. Enemy skill slot 168 is 強酸 at FD:3850, **Acid**. The original records remain in place. Nine combinations of caller, owner and origin use the translated graphics in event B44. Other formations still need separate evidence.

| Panel | Observed owner and origin | Appearances | Clear space in console pixels |
| --- | --- | ---: | --- |
| Red Wrapper target | 153D, 154C, 155B, 156A, 1579 at 0105 | 20 | 3 left, 21 right |
| Wrapper below the attacker | 1597 at 120B and 15A6 at 1909 | 4 | 15 each side |
| Acid above the battle | 1597 and 15A6 at 0105 | 2 | 6 each side |

For final visual review, the red target follows the other targets’ left inset. The two blue panels center the Bold lettering. The original window sizes and positions remain intact. These are enemy labels without a speech exclamation mark.

## Timing and safety

- The upper reader replaces the long jump at 5E:D354 with one to ED:6188. This 39-byte comparison occupies verified padding within the earlier battle reservation. It reaches the existing Ultrasonic Wave checks after the same 124 master clocks. On other unrelated pointers it reuses X from C2:CC76 to reach FE:AADC after the same 134 clocks.
- The original Wrapper path at 1105 remains in place. The branch operand at 5E:B395 routes other origins through 5E:B3BB. Two guarded lower strips handle the two observed formations. Starting the native drawing loop one character later saves different amounts of time at these tile origins. The initial `3023caf4` trial passed the field columns but returned 20,942 master clocks early in the assisted snow call. The separate delay for 1909 restores the same scanline, within eight master clocks. The earlier image can be regenerated with `d.apply(base, d.FIRST_PARAMS)` and remains a negative test.
- The red target check replaces 10 bytes of padding at 61:8D77. It preserves the 128 clocks on unrelated pointers and branches to 61:8DBF on a candidate. The following 16-bit load replaces both accumulator bytes and the sign and zero flags.
- The other reserved ranges are 6D:5640–57FF and 6D:A300–A7FF. The builder checks prior reader bytes, mirror and padding contents, earlier direct references and the current script directory. All 15 edits are bounded and disjoint. No field handler, event, game statistic or random-number generator is patched.

## Evidence

Two cold Snes9x runs agree through all 214,724 controller samples, including event, clock, party and random cursor. The complete work RAM digest differs on 2,375 samples during graphics updates and before the game clears the remaining scratch bytes. The last difference is frame 208,257. Every subsequent digest agrees through the end. The CPU and register samples at all six cold checkpoints agree.

Three clips resumed from each side’s own checkpoint cover 11,547 native frames. Their field traces must match the corresponding slices of the cold runs. The verifier checks ink, outline, margins and every pixel outside each label. Exactly 612 frames change. Five of the 149 detailed CPU snapshots fall inside an active draw at frames 59,817, 59,818, 61,512, 81,106 and 207,625. The next samples match. Every sampled memory difference is limited to drawing state, stack or known tile buffers.

The 62 assisted Mesen transfers check the exact incoming request, return registers, stack pointer, scanline and both 14,336-byte screen buffers. All nine matches return in the same frame and scanline. Acid takes six more master clocks, the lower names six and eight, and each red target 24. All 28 earlier or unrelated requests return at the original clock. The remaining 25 deliberately mismatched requests for those same sources leave the native pixels intact. Twelve finish one scanline later, with a maximum delay of 638 clocks. Other encounters using those same sources should be checked when reached.

The extra palace route, checkpoint fight, and Khalid recordings match Anemone byte for byte across the checked artifacts. So do the two cold Yarmouth runs and the paired rush, matador and pierce continuations. These checks include the earlier palace and Warbat regressions.

## Recheck

The same 15 edits applied to Nigella `d5c3071f` give `ba167e641f59e38a3c56a3733f5f122b5a9b675cf2f2677cb08d039fc098a35f`. Its [fresh paired review](../work/dogrose/nigella/index.html) uses the same controller inputs and observation pins.

Run `PYTHONPATH=. python3 -B -m unittest tests.test_dogrose` for the recorded tests. The following calls can be used from Python in the project root.

```python
from tools import dogrose_check as q

base = q.d.a.read()
trial = q.d.apply(base)
root = q.u.FINAL
q.verify(root, base, trial)
q.previous(root, base, trial)

from tools import nigella
base = nigella.read()
q.verify(q.d.ROOT / 'nigella', base, q.d.apply(base))
```

To record a new isolated comparison, choose an unused directory under the local work tree. Call `q.u.record(root, base, trial)` followed by `q.publish(root, base, trial)`. The latter verifies the paired evidence and writes the gallery and results. The supplemental `q.u.regression(root, base, trial)` and `q.previous(root, base, trial)` use Anemone’s original palace recordings as their reference. The core comparison accepts a different verified parent with unchanged battle inputs. Cartridge hashes on each side are checked separately from the pinned observations.
