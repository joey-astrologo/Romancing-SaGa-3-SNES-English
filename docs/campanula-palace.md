# Campanula • preserving Khalid’s fourth row in Loanne

[Julian’s ordinary sword lists and shortcut checks](../work/campanula/palace/finish/index.html) · [Timing and screenshot counts](../work/campanula/palace/finish/results.json) · [Initial Campanula controls](campanula.md)

The revised trial on Lily’s story layer has SHA-256 `9700233931bf5c1306b71ccd26656d2307a2e3a8936dcbf108169b03847f7064`. The same guarded operation on Acacia gives `e339d356d835b81ebc36da0ac50f24c20bf981835e0a287bbc003f768c912381`. These are private tests.

## Diagnosis

In the third-position Katarina replay, Khalid opens Khamsin at B4A. The skill at FD:2874 is in row four, one row below Julian’s Brusque Slice. The existing palace table has no record for low byte 74. The old fallback ran through the width reader and original D9 dispatcher. The new dispatcher checked whether the name was eligible before rejecting that row. Both paths drew the Japanese name. They paid different costs to do so.

The original Lily trial first differed from Daisy at frame 24486. Of the 2,827 field samples, 113 whole-memory digests differed. The graphics-buffer checks diverged at 24486, 24497 and 24568. Every video frame and every other field matched. The assisted Mesen request for FD:2874, owner 154C, position 0A04 and five cells reached FE:AADA 384 master clocks later with three fewer stack bytes occupied. Adjusting a wait at the front of the row did not restore the earlier interrupt behavior.

## Correction

The miss at 68:862F now jumps to a private copy of the original FastROM path. The timings and stack operations on this path matter even when the final picture is the same. Normal palace table matches keep their prior route. The default overlay remains reproducible for comparison.

| Address | Size | Purpose |
| --- | ---: | --- |
| ED:6B60–6BE9 | 138 | Original width reader. The non-seven branch reaches ED:6B28. A duplicate long jump keeps the seven-cell continuation in range. |
| ED:6B28–6B40 | 25 | Earlier width exits with the original low-source branch redirected to ED:6350. |
| ED:6350–6366 | 23 | The complete pre-Campanula D9 fallback, including Aim’s bank byte. |
| 6A:9B60–9B6C and 6A:9B9F–9BA3 | 13 + 5 | B restoration distinguishes B4A from other events with the same low byte. |

The builder checks every new span for raw 24-bit pointers anywhere inside it, along with the original FF bytes or mirror identity and active event boundaries. It checks the previous lookup, code and branch bytes before writing. ED:6380–643F had potential pointer collisions and was excluded.

The earlier artificial third-row B4A translation is deliberately excluded on both initial draw and B. This avoids a mixed label when a player cancels a shortcut. A separate 1B4A alias fixture still translates the third row in both paths. The controller route retains Julian’s two translations on all 18 ordinary lists. His side margins and font are unchanged.

## Evidence

* All ten palace comparisons match Daisy. The tests include the regular approach, fight, full Khalid recording, both Jasmine shortcut tapes and all five Narcissus variants.
* The longer third-position branch through 27617 matches all 5,827 field samples, the complete command and video logs, the last screenshot and terminal work RAM. This includes the original mismatch at 24486.
* The 57 initial and 78 restore probes in Mesen compare all 5,120 bytes of the five-row buffer, source arguments, registers, stack and instruction frames. Six assisted palace initial requests match the complete draw log, including the internal FE:AADA sample. The two assisted B4A restores for FD:2874 retain the original tiles and finish 480 master clocks later on the same scanline. All measured deltas are pinned. No general cycle identity is assumed.
* The standalone proof uses Lily’s original story-only control recordings on the same controller inputs and freshly records the corrected image. The controller checks compare Thomas’s full walk, Sarah and Ellen through 65001, all 18 menu clips and three branch recordings. The earlier [Campanula notes](campanula.md) describe the visual masks, moving windows and transient graphics transfers.

## Local verification

Run `PYTHONPATH=. python3 -B -m unittest tests.test_campanula tests.test_campanula_palace`. The second module checks the rejected Lily comparison as well as the correction.

For a compatible combined study, use a new empty location and the cartridge immediately before this layer.

```python
from tools import campanula_palace as p
trial = p.apply(base)
p.u.record(root, base, trial)
p.assisted(root, base, trial)
p.publish(root, base, trial)
report = p.verify(root, base, trial)
assert p.render(root, report) == (root / 'index.html').read_text()
```

The extended palace comparison uses `p.palace_routes(p.ROOT, trial, lily.parent.FINAL / 'routes', lily.FINAL / 'katarina/base')` on the retained Lily revision. It checks both controller tapes and the earlier recording digests separately.
