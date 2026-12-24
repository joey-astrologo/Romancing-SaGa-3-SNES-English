# Ash spell follow-up

[Paired Mesen frames](../work/ash-spells/proof/index.html) · [Recorded results](../work/ash-spells/report.json)

This private experiment adds the approved three-pixel gap before the exclamation mark in **Squall!** and **Water of Life!**, both command names, and the **MP** cost label to the joined Ash image. It leaves the Ash build and earlier Radom experiment intact.

| Input | SHA-256 |
| --- | --- |
| Ash control | `5b6124b1efe134b500d01a51476518e237893cacf37fcdb16fba8bd63908170f` |
| Joined trial | `fc79fea6c0971fc65530e4a3dce7e0a74cc95b7c5d10342804cf4d69a278e980` |

## Why the command reader changed

On the same Ash control, the MP tile alone and the MP tile plus the Squall announcement both preserved the army replay. Adding only the old Squall command hook to MP changed the field trace at frame 23,003. The old hook took a long jump for every short command that reached the Parry check.

The revised reader retains the original load and comparison against `$2856` at `FF:E634`. Lower pointers fall through on the same instruction schedule. A pointer at or above that value branches to `FF:E6AE`. Equality takes the original Parry renderer, moved two bytes with its relative exit adjusted. Greater pointers reach the existing Water of Life and Squall checks, then return directly to `FF:E63D`. The full command page and every edited source range are guarded. No new WRAM or game logic is required.

This is a frame-tested result. The Parry path still executes an extra untaken branch. A separate experiment that removed the equivalent two CPU cycles passed with Squall alone but failed with both spells. Changes to these readers or the base require another complete replay.

## Results

- The Snes9x army run passed all 18,347 battle samples. The field and battle traces also matched the immediately preceding Ash run byte for byte.
- Mesen recorded Squall from power-on with controller input. Water of Life used a test-only substitution in Thomas’s command list. Its target started at full HP. This checks display, targeting, timing and MP use. It does not measure the healing amount.
- The two spell pairs matched 5,600 sampled combat frames. Both costs fell from six to five MP. Checks cover the letter pixels, outline, frame rails, cost positions, native punctuation and staged tile strips. The assisted boss routes retained three and four Doppelslasher calls with identical traces, results and speech.
- The eight extended item routes covered 54,517 samples and 104 screen pairs. Against Ash, every first encounter, inventory, menu sequence and initial field return passed. Five routes matched through the end. Three showed later roaming differences. The independent comparison to the older forest control also passed its existing checks, with four later roaming differences against that earlier baseline.

| Item | First changed roaming frame against Ash | Next fight loaded in Ash | Next fight loaded in trial |
| --- | ---: | ---: | ---: |
| Quality Balm | 13,801 | 15,823 | 15,849 |
| Panacea | 14,663 | 14,990 | Outside the recording |
| Celestial Dust | 14,719 | 15,848 | 15,480 |

The Celestial Dust replay matched at frame 13,515, including the retired enemy record at `7E:20A2` that differed in the previous experiment. The later enemy group changed from two to three on this route. The trial changes no combat calculation, randomization or encounter code.

## Recheck

Run `python3 -B -m unittest tests.test_ash_spells tests.test_combat_next`. The private replay cases require the local images and recordings. The offline check can also be called directly.

```python
from tools import ash_spells as s

base = s.BASE.read_bytes()
image = s.overlay(base)
assert s.r.sha(image) == s.TRIAL
results = s.verify()
s.spells.gallery(s.ROOT / "proof", base, image, ash=True)
```

To regenerate all recordings, pass a fresh directory under `work/ash-spells` to `s.capture(directory)`, then call `s.verify(directory)`. The matching Ash control includes the army and item recordings in `work/ash/base`. A composer using Radom as the source of guarded ranges can use `s.edits(s.spells.CART.read_bytes())`. The original `combat_next.verify` and `verify_bosses` retain their prior behavior by default. Their explicit `ash=True` mode requires the fixed Ash control and rebuilds the candidate before inspecting any capture.
