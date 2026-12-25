# Thomas’s 42 battle spells on Sycamore

[All 42 spells](../work/sycamore-wide/index.html) · [Recorded checks](../work/sycamore-wide/results.json) · [Hawthorn timing fix](hawthorn-wide.md) · [Spell widths](laurel-wide.md)

The private Sycamore trial adds the last six English spell names to the 36 already present. The gallery shows each command and its announcement in **Thomas’s first spell slot**. Each name matches the supplied Steam skill record. The six wider announcements keep three clear columns before the exclamation mark. Hypergravity has eight pixels of space on the left and nine on the right because the lettering occupies an odd number of pixels. The other five center exactly.

## What the recordings establish

Mesen recorded 116 paired comparisons with 57 casts. Every spell from AA to D3 has an announcement. Squall occurs in ordinary play. The other 41 use a temporary selection in the test harness. These comparisons leave other spell positions, party members, formations and natural acquisition for separate testing.

* Squall uses a replay from power-on. The opening battle data, inventory, event traces and announcement match the guarded parent.
* Wind Dart, Air Slash, Libation and Water of Life use the earlier assisted opening fixtures. Each retains its prior action frames, battle data, command lettering and speech.
* Each of the other 37 spells has three replays. One keeps the original six MP and enemy stats. One checks the disabled command at zero MP. One sets Thomas to 99 MP and both enemies to 999 HP to give him time to act. The game chooses the cost and outcome. Hasten Time spends all available MP. Hypergravity spends nine MP when available and remains disabled at six.
* The three-state comparisons match on 94,900 actor and random cursor samples for 31 earlier spells and 19,610 for the six wider ones. All 101,878 observed brightness writes retain their frame, scanline, blanking state and value. Their largest horizontal change during vertical blank is 44 master clocks. The tests also pin the measured timing of the draw instructions. Dragon's Descent and Parhelion each cross a frame boundary during command drawing. Their tiles reach video memory on the original frames, 10578 and 10577 respectively.

For the six wider spells, both replays also match the corresponding Hawthorn records for staged tiles, actor data, speech and hardware observations. The other 36 use the English guarded Sycamore reference. The gallery includes before and after views for the six additions and shows the other 36 once each.

## Integration

The guarded parent is `5b5ee6d33ad9968c3b80b0f3924932252f1a923c6c08ded66ac8d5d37ab681e7`. The private trial is `b489d00aed8fbe4226da7cb35e4939e52ada53e4f6852989110893959ad8acd1`. The overlay checks the previous spell code before applying the wider layouts and Hawthorn speech selector. The actor dispatch at EA:0F69 and its timing guard at 5B:A3E8 stay intact.

On that trial, the eight extended Snes9x forest routes match the parent across 54,517 frames and 104 screenshots. The palace comparison matches 23,451 field samples, 6,684 battle frames, the entry checkpoint and battle stream. The story checks also cover 13 edited names. These route results apply specifically to the Sycamore trial.

## Magnolia

The [Magnolia gallery](../work/magnolia/spells/index.html) and [measurements](../work/magnolia/spells/results.json) use image `26137bdabfa5645056d4bd136f07f16962dfa60d7e075fe9a99143f048318e2e`, which combines the spell changes with the approved audience pacing. All 116 spell cases were recorded again against the saved Sycamore controls. The new measurements match every approved spell result, including the 57 casts and the timing of the internal drawing steps. Magnolia’s palace checks run separately.

## Recheck

Run `python3 -B -m unittest tests.test_sycamore_wide tests.test_hawthorn_wide tests.test_laurel_wide` with the private recordings and source images available.

```python
from tools import sycamore_wide as m

base = m.CART.read_bytes()
image = m.build()
report = m.verify(m.ROOT, base, image)
m.gallery(m.ROOT, base, image)
```

For fresh spell recordings, call `m.capture(folder, base, image, workers=3)` in a new directory. Pass `controls=m.ROOT / "control"` to reuse the recorded Sycamore control after the image check. Call `m.spell_checks(folder, base, image)` to validate only the spells. A later combined image needs its independently verified SHA-256 in the `candidate` argument to capture, verification and gallery generation. The verifier checks the changed spell and actor code against the reviewed trial and pins the timing and outcome records.
