# Peck and Crossbolt

[Three paired views](../work/redwood-actions/index.html) · [Measurements](../work/redwood-actions/results.json) · [Action reader](../asm/redwood_actions.asm) · [Verifier](../tools/redwood_actions.py) · [Tests](../tests/test_redwood_actions.py)

The private trial adds two upper action titles to Redwood. Both follow the English Steam wording and use the existing Bold lettering. The SFC bytes, Japanese text and Steam records are checked together. No punctuation is added. The lower name ガルダウイング remains Japanese in this comparison.

| Source | Steam record | Japanese | English | Observed actor | Original cells | Clear pixels left/right |
| --- | --- | --- | --- | --- | ---: | ---: |
| FD:3350 | enemy_skills 40 | クチバシ | Peck | 1597 | 4 | 20/21 |
| FD:3C92 | formation_skills 21 | クロスボウボルト | Crossbolt | 1588 | 8 | 36/36 |

The original borders leave 66 interior pixels for Peck and 122 for Crossbolt. The verifier checks every stroke and outline. Peck uses 128 white and 128 outline pixels. Crossbolt uses 241 white and 247 outline pixels. Every changed pixel in the paired controller screenshots falls inside the original title. The spare pixel for Peck goes on the right.

## Controller evidence

The Snes9x recordings start from power-on. The game chooses each action. The three pairs in the gallery use frames 16,806 and 24,672 in Monika’s eight-W route and frame 14,883 in Khalid’s opening.

| Route | Peck selection frames | Crossbolt selection frames |
| --- | --- | --- |
| Sarah · Luna | None | None |
| Sarah · WWWWWWWW | 23,156 | None |
| Monika · Luna | 19,514 | None |
| Monika · WWWWWWWW | 16,784 and 24,013 | 24,650 |
| Ellen · Luna | 22,281 | None |
| Ellen · WWWWWWWW | 22,451 | None |
| Khalid · opening | 14,861, 18,113 and 19,271 | None |

All six name routes match through frame 36,999. The 214,590 input and field samples and 174,000 overlapping battle samples agree, including party, bag, flags, battle data, field movement and RNG. In a separate diagnostic log 227 rows differ. The verifier pins each byte pair. Of these, 222 differ only at the stack probe. Four show different intermediate source pointers. One samples the temporary two-cell advance on Crossbolt. The approach and return events, map positions, controller sequence and post-camp movement all agree.

The 76,480-frame Khalid campaign reproduces all 49,129 opening trace rows, 19,699 army samples, 24,851 field rows, 6,684 boss samples and 54 original pictures. That includes the two [palace Kick titles](redwood-boss.md). Eight assisted Julian item replays also match their 54,517 recorded samples, 40 full work RAM snapshots and scheduled pictures.

## Guard and timing

The private control is `dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6`. The two-title trial is `82cc423467790ed4d8a57b65075f69aef78d5c933704e5201e802da5a703c0c8`.

The lower dispatch at FA:5E5A now tests 3350. The 358A threshold and current Kick and Sylvan Dart paths stay in place. The reader checks 34CC before entering Feint, with a short timing adjustment in the Feint path. The high dispatch at 5E:6B8C checks Crossbolt after both existing titles miss. Each new title requires the exact bank, pointer, origin 0105, width and actor. The original cartridge data remains intact. Eight bytes of new jumps at 5E:6C10 and 5E:6C19 lie between existing readers. Code and the two pairs of 144- and 256-byte strips occupy parts of 5E:A000–A51F. The builder checks the original mirrors, prior instructions and absence of direct references to the new entry addresses.

An early timing attempt changed Monika’s idle motion after camp. Short Snes9x checkpoints before each action helped tune the wait lengths. Fresh power-on comparisons on the final assembly show no such drift. The tests trace all 65,536 possible source values with an unrelated actor through the old and new dispatches and compare the stack, accumulator and destination. They separately exercise all actor values for both new sources, bank and width guards, and nearby origins.

The [assisted title test](../tests/mesen/redwood_actions.lua) uses a fixed Defend setup and temporarily substitutes only the display arguments. Peck returns four master clocks later, Feint at the same clock, and Crossbolt ten earlier. A [separate rejected-actor test](../tests/mesen/redwood_reject.lua) sends Peck to 15A6 and Crossbolt to 1597. Both retain their original Japanese graphics, with 384 and 388 extra master clocks respectively. The intervening Kick title returns at the original clock. All six calls retain their frames, scanlines, registers and stack depth. The verifier checks the saved interrupt locations at 09FA–09FC, all other direct-page bytes, the two strips where accepted, all unchanged graphics where rejected, and all 2,800 state samples per fixture. Two ancillary images of the moving canopy can have different animation phases. Differences are accepted only for reviewed full-frame hashes.

The wrong actors were deliberately supplied. No additional nonmatching sources passed through the new comparison ranges during the six recorded name routes. Other unobserved commands after the changed thresholds can pay an extra comparison. These results do not establish timing on every enemy or party layout.

## Reproduce

Run `python3 -B -m unittest tests.test_redwood_actions`. The private evidence uses the previously recorded Redwood camp and item controls in `work/redwood/trial/kick/final` and the palace reference in `work/redwood/trial/kick-boss/trial`.

```python
from tools import redwood_actions as a

image = a.apply(a.CART.read_bytes())
report = a.verify()
a.gallery()
```

For a fresh recording, call `a.capture(folder, workers=2)` then pass the folder to both verification calls. For an isolated comparison within a joined experiment use `a.capture(folder, control, image, workers=2)`, `a.verify(folder, control, image)` and `a.gallery(folder, control, image)`. Supply both cartridge images as bytes. These calls check the prior instruction ranges, confirm that only this overlay separates the pair and record both controls again.

## Canopy animation on Sequoia

The first integration exposed two previously unrecognized full-screen images on the ancillary Defend pictures. A [second fixture](../tests/mesen/redwood_light.lua) takes a sequence of screenshots and dumps all 65,536 bytes of VRAM, 544 bytes of sprite memory and 512 bytes of palette memory per frame. It keeps the original input script, both the accepted and rejected actor sequences, and the existing timing and state checks. A second run begins that sampling one frame earlier to capture alternate presentation phases. The emulator can return the same presented frame on consecutive requests.

Across the eight recordings, each of the 27 common video-memory snapshots at frames 10,584–10,599 and 13,190–13,200 agrees byte for byte across control, trial, both actor sequences and both sampling schedules. Each full-screen hash below also appears at the indicated request frame on **both** cartridges. Only these complete images are accepted for the two ancillary shots. A phase cannot substitute for one from the other shot. The action panel pictures and clock checks are independent.

| Frame for first picture | Full PNG hash prefix | Frame for final picture | Full PNG hash prefix |
| ---: | --- | ---: | --- |
| 10,591 | ded86efa | 13,197 | 1d5d996b |
| 10,592 | e6522ee8 | 13,198 | 00bbeeff |
| 10,593 | ce494ede | 13,199 | 9fe2ab78 |
| 10,594 | 57bb861a | 13,200 | 4c601b9f |

The two new observations were 10,591 and 13,199. To recheck the stored pair, use the following. To make another independent recording, call `a.capture_light(folder, *pair())` on a new folder before checking it. A run that misses any required phase will fail the study even if the cartridge state matches.

```python
from tools import redwood_actions as a
from tools.sequoia import pair

a.verify_light(a.ROOT / "light", *pair())
```
