# Sylvan Dart in Julian’s opening

[All 18 paired action captures](../work/dogwood-sylvan/index.html) · [Corrected timing](../work/dogwood-sylvan/results.json) · [Earlier timing](../work/dogwood-sylvan/prior.json) · [Faye](dogwood-faye.md) · [Code](../tools/dogwood_sylvan.py) · [Assembly](../asm/dogwood_sylvan.asm)

The Japanese action at FD:358A, エルフダート, matches Steam enemy skill 97, **Sylvan Dart**. The test checks both Japanese records, the ten original bytes and the English string against the local archive. This is an action title without an exclamation mark. The command retains its six-cell window. The lettering uses 305 white pixels and 284 outline pixels. After centering there are 14 columns before the strokes and 15 after them.

Every recording includes the [Faye name fix](dogwood-faye.md). The only visible change in these comparisons is the action title. The fixtures give Julian each item in turn. Snes9x then receives the same controller input on both versions, with no changes to the enemy roster or attack selection.

| Item setup | Second actor 15A6 | Third actor 15B5 |
| --- | --- | --- |
| Balm | 11074 | 10890 |
| Quality Balm | 10890, 13022 | 11074 |
| Supreme Balm | 10890, 13022 | 11074 |
| Panacea | 10890 | 11074 |
| Depetrifier | 10890 | 11074 |
| Faerie Stone | 11014 | Wind Dart at 11194 |
| Celestial Dust | 11074, 12862 | 10890 |
| Everfrost Crystal | 11074 | 10890 |

The table gives screenshot frames. Eleven uses occur on the second enemy and seven on the third. The verifier checks every opaque letter and outline, all pixels outside the label, the separate Wind Dart panel and every other scheduled screenshot. It pins all 666 temporary command differences across the 18 renders, each lasting 37 RAM observations. These include the staged rows, interrupted stack words and temporary cursor changes. All 54,517 battle and field samples match, including the random cursor, bag, encounter state, return to the map and subsequent roaming. All 40 post-battle 128 KiB snapshots match on the balanced trial. The separate Monika WWWWWWWW replay matches on all 35,900 trace records, the state stream and 37 screenshots.

## Timing controls

* Base `465789b2d0666f0cf8d5ab4439e9d7c35237a391297781add7305939d2a2a95f` adds Faye in the third position.
* Rejected `5d70cecb3239b913cb86ca9ff7bf672391540feb1dbf6fd5b33ad45385b8002b` matched one assisted Mesen timing test. The Celestial Dust replay caught a changed word in the battle clear at 13515, followed by a different field countdown at 13652.
* `apply` reproduces `914124ebf82d39c02b5eba7b6812ef2530a708de559fc1a227f548fff2ddb44f`. It restores all sampled gameplay. In Supreme Balm a stack trace at 13001 still differed at 1F31–32. Those bytes retained 00 CF instead of 49 BD across five later snapshots.
* `balanced` produces `d50b33efa6d554a6c8655a6e7fe9ada381bcb9ca835998cecaffe3664d12bf6d`. Only the ordering of instructions at 5E:6CC5–6CFC changes. The same delay runs before the additional call, keeping the stack clear of the extra return address during the earlier interrupt. The five Supreme Balm snapshots now agree byte for byte.

The [assisted Mesen probe](../tests/mesen/dogwood_sylvan.lua) supplies a display source and actor only for a single draw at a time on the Defend route. It checks Sylvan Dart, Feint and the unrelated FD:35B2 fallback. The first returns four master clocks later in the earlier trial and two earlier in the balanced trial. Both remain on the same frame and scanline. Feint and the fallback match exactly. The tests validate the command buffer, return registers, status, direct page and 2,800 state samples. For Sylvan Dart the recorded interrupt PC changes from FE:AEBB to FE:AE64 in the balanced trial. No other direct-page byte differs. The gallery uses the real Snes9x turns for placement.

## Layout and scope

The branch at FA:5E5D sends the 34CC–3615 range through a four-byte jump in the FF padding at FA:5E7A. The builder checks the complete existing dispatch, native and current padding and absence of direct three-byte references to that gap. The new code at 5E:6C80 and two 192-byte rows at 5E:6D20 occupy a verified mirror below 5E:7000.

Feint retains its native bank, source, position and actor checks. Three NOPs inside its existing ED:5E7D reader, using three bytes of its padding, and a three-iteration reduction in the D9:E150 delay compensate for the additional bank transfer. The entry and shared failure addresses are unchanged. Other actions in this range return to FE:AADA. The new render is restricted to FD:358A, origin 0105, width 6 and actors 15A6 or 15B5. It skips the initial single-byte glyph during native setup, restores the source and cursor, and copies the two English rows. Other fights and untested actor positions remain outside this proof.

## Reproduce

Run `python3 -B -m unittest tests.test_dogwood_sylvan tests.test_dogwood_faye`. Use these calls to verify existing recordings.

```python
from tools import dogwood_sylvan as s

balanced = s.verify()
earlier = s.verify(early=False)
s.gallery()
```

For a fresh private pair, use `s.capture(folder, early=True)` then `s.verify(folder)`. To repeat the earlier variant, use a different folder and pass `early=False` to both functions. The local gallery compares both variants and requires both sets of recordings.
