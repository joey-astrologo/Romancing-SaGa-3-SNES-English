# Warbat’s attacks in Yarmouth

[Before and after](../work/redbud-wave/aligned/index.html) · [Recorded measurements](../work/redbud-wave/aligned/results.json)

This isolated layer follows Redbud’s [party and target names](pansy.md). It changes only the upper action names on the Yarmouth square battle’s Warbat turn, with no change to the underlying skills. The lower Warbat name, party name headers and command list stay in place. Lightspeed uses a different speech renderer and still appears in Japanese.

| Original | Steam name | Enemy skill slot | SFC record | Width inside title | Left and right ink gaps |
|---|---|---:|---|---|---|
| 毒牙 | Poison Fangs | 31 | FD:32F6 | 32 to 72 px | 2 and 3 px |
| 超音波 | Ultrasonic Wave | 150 | FD:379C | 48 to 88 px | 3 and 3 px |

The original ten-byte records and both personal archive languages are checked before patching. The second record is distinct from the earlier Ultrasonic Wave at FD:37A6. The two have the same English name. Neither action takes speech punctuation.

## Spacing and overlap

Both panels retain their original left edge at x24. The right edges move from x69 to x109 and from x85 to x125 inclusive. Their height stays at y3–26. For final polishing, the lettering sits in the flat interior starting at x30. The odd spare pixel on Poison Fangs goes on the right. Ultrasonic Wave uses the same width as the earlier enemy’s title. Each panel extends exactly five 8-pixel tiles.

The paired video verifier checks every changed frame. The control’s 40-pixel extension area still matches the background 40 frames earlier. The trial must match every pixel outside the title, including the lower label, all three party members and the Warbat sprite. The border corners, white strokes and dark outlines are checked on every affected frame.

## Cartridge

The parent digest is `27adfedeb9eee76e651d4f5af7762e00f39e1125faea7ad51a0fad7a2f9f24c0`.
The trial digest is `5fdc72f5fbca4733af20e9eafe553e5a09f90b753a9843cd5d01b1af5133095a`.

The [builder](../tools/redbud_wave.py) changes the failed comparisons at 5E:A004 and 5E:D304. Their match paths remain intact. Four-byte jumps at 5E:A07D and 5E:D354 lead to the [readers](../asm/redbud_wave.asm) at 6D:A810–A8B3 and 6D:A900–A9A1. The masks occupy 6D:AA10–AB6F and 6D:AC00–AD9F. No allocation reaches the potential earlier operand at 6D:ADAD. The guards require matching previous code and unmodified mirrors, check direct long operands, exact destinations and event ranges, and pin the native border graphics. Computed addresses cannot be ruled out by the static scan alone.

Both readers require the original source and FD bank, event 0B3C, actor 1597, position 0105, record length 10 and the corresponding cell count. The reader skips one two-byte glyph, retains the native cursor handling and restores the original source and position. It replaces both title strips and extends the top and bottom edges with the native border tiles. The waits compensate for the saved draw work.

## Recorded evidence

The controller-only Snes9x runs use the same 54,350 inputs from power-on. Both reach the same battle with an identical serialized checkpoint at 50,240. Event state, positions, party, random cursor, timings and defeat agree. All 16 later CPU and register samples agree. The full RAM hashes differ at 1,951 frames between 50,642 and 54,166. The sampled differences are confined to the expected title and border strips, the return stack and five transient copies of the interrupted instruction address at 09FA–09FB. The verifier checks the exact scratch values. All RAM hashes agree from 54,167 through the extended 9,000-frame idle period, ending at 63,349.

| Controls | Poison Fangs frames | Ultrasonic Wave frames |
|---|---:|---:|
| Ordinary attacks | 102 | 68 |
| Souffle returns from Defend | 7 | 34 |
| Robin returns from Defend | 34 | 0 |

Five natural attacks occupy 34 frames each. Two additional checkpoint tapes test alternate controller input. The Souffle tape ends partway through a second title. Across these 8,005 frames the only 245 visual differences are the upper titles. The extra idle run repeats the ordinary route and is counted separately.

The [Mesen probe](../tests/mesen/redbud_wave.lua) supplies title arguments in a saved battle. Its two successful cases return on the same frame and scanline, with matching registers, processor flags, stack pointer and staging buffers except for the four expected strips. Poison Fangs changes no master clocks. Ultrasonic Wave returns six clocks earlier. Eighteen fallback tests include invalid actor, event, origin, width and length, plus eight other title sources. All preserve the original picture buffers and return registers. Six earlier action checks retain exact clocks. Rejects can cost up to 602 clocks. The synthetic eight-byte Poison Fangs case returns one scanline later, on the same frame. The actual record has ten bytes.

## Recheck

Run `python3 -B -m unittest tests.test_redbud_wave`. The recorded pair is checked by `tools.redbud_wave_check.verify()`. For fresh recordings, use an unused directory.

```python
from tools import redbud, redbud_wave as wave, redbud_wave_check as review

control = redbud.read()
image = wave.apply(control)
root = wave.ROOT / 'repeat'
review.run.record(root, control, image)
review.publish(root, control, image)
```

For a separately combined pair, inspect and pin `tools.pansy_check.digest(root, side)` for `control` and `trial` in that order. Supply the two digests via `pins=` to the verifier or gallery writer. The default pins are for Redbud and this layer alone.
