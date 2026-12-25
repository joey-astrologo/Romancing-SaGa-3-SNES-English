# Spell positions on Magnolia

[Julian, Thomas and Sarah](../work/magnolia_slots/proof/index.html) · [Replay results](../work/magnolia_slots/proof/results.json) · [Compare all 42 announcement margins](../work/magnolia_slots/review.html) · [Measurements](../work/magnolia_slots/margins.json)

The 42 first-row spell names on [guarded Sycamore and Magnolia](sycamore-wide.md) cover Thomas’s measured opening position. The name reader uses the actor record, command row, window width and speech coordinates. A different position can reach the Japanese renderer even for a known spell. This private trial checks five positions and repairs two of them.

| Route | How reached | Observed result |
| --- | --- | --- |
| Julian, Sunshine | Choose None as his signature weapon and press Left in his first forest turn | English command and announcement, 5 → 4 MP |
| Thomas, Squall after Wind Dart | Assisted school flags, seven-cell panel | English second command, existing English speech, 6 → 5 MP |
| Thomas, first-row Squall | Ordinary opening and a separate replay from the saved checkpoint | Unchanged English command and speech |
| Sarah, Squall | Assisted water school and 6 MP | Japanese command and speech |
| Thomas, Water of Life after Squall | Assisted second spell entry, four-cell panel | Japanese second command with English speech |

The three assisted cases set only the recorded battle fields. The game constructs the list at FE:D687 from the school flags at actor offset 58 and spell entries from offset 3F. These fixtures establish rendering and behavior under those conditions. They do not establish legal school combinations, acquisition, other layouts or actors.

## Timing

Julian’s replay starts at power-on and uses the controller through the opening. He has Sunshine without any observer write to his character. The command reaches VRAM on 9739 and the announcement on 11229 on both images. The name draw finishes on 11225 instead of 11224, with the punctuation ready on 11225 in both. Victory appears on frame 12125. Thomas’s two-row command transfers on 10581 and 10582 on both images. His assisted Wind Dart and Squall battle continues into the next turn at the 12600 cutoff.

The five comparisons match on 11,750 actor, field-party and random-cursor samples. The verifier projects the actual changed tile strips onto 235 samples of VRAM, sprites, palette and layer configuration. The 6,698 observed brightness writes retain their scanline, frame, blanking state and value. The largest horizontal difference is 52 master clocks inside vertical blank. The moving scenery in some panel screenshots can be one pose apart. The letter, outline, cost and cursor checks use the opaque pixels. A separate ordinary Squall replay from power-on matches the original opening, battle state, announcement and subsequent menu route.

## Margins

The [comparison](../work/magnolia_slots/review.html) places each actual capture beside a centered SVG mockup. It counts only the flat paper between the two curved columns at each end. All 42 Thomas captures match the Bold letter masks with three clear pixels before the exclamation point. Thirteen are centered within one pixel. Moving the other 29 would take between one and twenty pixels. Both Julian and Thomas have Sunshine at 36 pixels left and 31 right. Moving the complete label three pixels left would leave 33 and 34. The mockup keeps the window, characters and background in place.

## Reproduce

The private image uses Magnolia `26137bdabfa5645056d4bd136f07f16962dfa60d7e075fe9a99143f048318e2e` as its parent. The trial hash is `fcc392a2b1eb25cef9e0efab3fee395f116484e67b93cfda60c458bb3114c0b9`. The branches use previously verified 5B padding and the spare mirror at 5B:57B8 and 5B:F000–F35F. No saved actor record or existing release changes.

Run `python3 -B -m unittest tests.test_magnolia_slots` with the private captures. To record a fresh comparison call `m.capture(folder)` in an empty directory under `work/magnolia_slots`. Two workers record the trial and control. The ordinary Magnolia power-on checkpoint is shared for the assisted cases.

```python
from tools import magnolia_slots as m

folder = m.ROOT / "proof"
m.gallery(folder)
m.review(folder / "trial/none/speech.png")
```
