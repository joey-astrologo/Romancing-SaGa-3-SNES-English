# Anise combined combat comparison

[Before and after gallery](../work/anise/field/combat/index.html) · [Private results](../work/anise/field/combat/results.json)

The control is `no-names` (`902a7bfd`). It contains the same event and roster edits as Anise (`490cefee`). The verifier reassembles the final image from that control and the 30 sorted patches from the [Peck and Lobo work](anise-peck.md). It checks both full hashes. The similarly named `no-road` image already includes the battle titles, so it cannot isolate these edits.

## Controller evidence

| Route | Comparison |
|---|---|
| Thomas | Both cartridges used the same 137,415 inputs from `anise_road.readable(thomas_pidona.tape())`. The trial matched every work RAM digest from the independently recorded Anise route. All 13 victories, purse changes, quest checkpoints and final Pidona location agree. |
| Khalid | The 76,480-frame opening retained the 4 Archanoid draws on the street. The paired 9,860 detailed pictures include 128 changed frames. The 6,684 throne combat records agree. |
| Monika | The 37,000-frame run uses the test name WWWWWWWW. Archanoid appears after camp in two different positions at frames 36,203 and 36,666. The fight, party and input recordings agree. |

The Thomas observer stores 14,880 detailed pictures and RAM samples. Eleven lower names change 345 frames, Peck changes 34 and Lobo changes 32. The combined count is **380 distinct frames** because the upper Peck and lower Helldiver labels appear together for 31 frames. The verifier compares each allowed region independently and checks the ink and outline of both names in frame 90,989. Its RAM comparison accounts for the transient renderer and stack differences on 12,987 frames. Complete RAM hashes match from frame 101,375 to the end of the route.

## Assisted checks

Mesen replays the 11 earlier lower-name fixtures from [Clove](clove-actions.md). Three placements are identified separately in the gallery because the current Thomas and Khalid tapes do not exercise them. The second set of tests covers the new Peck and Lobo positions, the existing Peck actor and the deliberately mismatched Lobo actor. It verifies their graphics, battle state, return registers, scanlines and measured clock differences. A mismatched Lobo actor still uses the original title and returns 242 master clocks later on the same scanline. That fixture demonstrates the fallback only.

## Reproduction

Run from the project root with the private Anise files and both emulators available. A new recording requires an empty destination. The verifier checks stored evidence by default.

```python
from tools import anise_combat as combat

combat.verify()
out = combat.ROOT.parent / "combat-repeat"
combat.replay(out)
combat.verify(out, write=True)
```

The focused tests are in `tests/test_anise_combat.py`. These checks do not rebuild or publish the release.
