# Scratch in the forest

[Enlarged comparison](../work/sequoia-actions/placement.html) · [All four openings with Scratch](../work/sequoia-actions/index.html) · [Results](../work/sequoia-actions/results.json) · [Assembly](../asm/sequoia_actions.asm) · [Tests](../tests/test_sequoia_actions.py)

The private cartridges add the upper action name **Scratch**. Both retain [Caldawing](redwood-caldawing.md) in the lower window. The source is FD:3256, Japanese かぎ爪, Steam enemy skill 15. The builder checks all ten original bytes and both text records. Neither option changes the original window.

| Trial | Clear left | Clear right | Change | Cartridge hash prefix |
| --- | ---: | ---: | --- | --- |
| Control | | | Sequoia plus Caldawing | 7792790a |
| A | 3 px | 7 px | Usual starting position for differences below ten pixels | 2130ec48 |
| B | 5 px | 5 px | Move the same letters two pixels right | c9edcdcc |

The placement choice remains open. Both variants use the same instruction bytes. The verifier reads the 50-pixel interior and requires every one of the 198 white strokes and 203 outline pixels. A changes only columns 31–73 of the original picture and B changes only columns 31–75, both within rows 7–21.

## Controller evidence

All three images ran from power-on in Snes9x. The game selected the actions with identical controller input. The gallery shows the first Scratch for each affected opening. Both Monika selections remain in the command log.

| Name route | Selection frames | Picture | Temporary diagnostic changes per trial |
| --- | --- | ---: | ---: |
| Sarah · Luna | 16,550 | 16,572 | 55 |
| Ellen · Luna | 17,561 | 17,583 | 12 |
| Monika · Luna | 24,596 and 25,736 | 24,618 | 65 |
| Ellen · WWWWWWWW | 25,583 | 25,605 | 5 |
| Monika · WWWWWWWW | None | | 0 |
| Sarah · WWWWWWWW | None | | 0 |

Each option reproduces all 214,590 field samples and 174,000 overlapping combat samples on the six routes, including position, flags, party, input, bag and RNG. Every other scheduled picture matches. Of the 137 separate diagnostic differences, 136 affect the stack sample. One catches the temporary source at FE:9DAA instead of FE:9DA6 on frame 16,823 of Sarah’s Luna route. The verifier checks every timestamp and both byte sequences.

## Reader and timing

After the existing tests for Bite and the other outer cases, the threshold at FA:5E69 changes from 2CDF to 3257. The two original exact tests for Shadow Weave and Rapid Volley still run first. The former fallback at 5E:62DE then jumps to the new reader at 5E:A800. The code ends at 5E:A873. Two 112-byte strips occupy 5E:A900–A9DF. The builder checks the original mirror and searches for direct references to the new addresses.

Only source FD:3256, actor 1597, origin 0105 and width three select the English art. Tests step the affected comparison range and exercise every actor, origin, width and bank value independently. Unobserved actions from 2CDF through 3255 now pass through additional comparisons. They still go to the native renderer. No other source within this interval was observed at the action selection on these routes.

The [assisted Mesen fixture](../tests/mesen/sequoia_actions.lua) temporarily substitutes display arguments for three turns and restores them after each call. Both options reproduce the same clocks. At C2:CC7C Scratch returns 48 master clocks early and reaches C2:CCA4 eight clocks early. Scratch at actor 15A6 keeps its Japanese image and takes 388 extra master clocks at both checks. Kick returns at exactly its original clock. All nine samples retain the same frame, scanline, registers and stack depth. The verifier checks the complete title buffers, direct-page bytes including saved interrupt return addresses, 2,800 gameplay samples, the command and lighting logs and the final VRAM, sprite memory, palette and master clock.

## Follow-up lead in the palace

The [earlier Khalid observer](redwood-boss.md) recorded **Headbutt** at frame 66,058. Its full work RAM capture has FD:360C at 09AA, attacker 1597 at 099E and 0105 / 0005 at 097E and 0980. Steam enemy skill 110 matches ぶちかまし in the original cartridge. The five-cell title has room for the Bold spelling with estimated margins of 17 and 18 pixels. This is a layout measurement. It still needs a fresh controller replay with matching pixels and boss results before a patch is considered. The current upper reader sends this case through the nonmatching Kick path. Neither Scratch option changes that path.

## Reproduce

Run `python3 -B -m unittest tests.test_sequoia_actions`. The hash guard uses the local Sequoia image beginning with `4922b7f1` and the Caldawing overlay control from the earlier two-title study.

```python
from tools import sequoia_actions as s

control = s.parent()
a = s.apply(control)
b = s.apply(control, shift=True)
report_a = s.verify()
report_b = s.verify(shift=True)
s.gallery()
```

For fresh recordings, use `s.capture(folder, workers=2)` followed by `s.capture(folder, workers=2, shift=True)` and `s.gallery(folder)`. The second recording reuses the original control. For a joined trial use `s.capture(folder, base, image, shift=choice)` and `s.verify(folder, base, image, shift=choice)`. Each pair must differ only by the selected title overlay and checksum.
