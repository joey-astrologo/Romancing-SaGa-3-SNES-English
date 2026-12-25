# Six wider battle spells

[Before and after gallery](../work/laurel-wide/index.html) · [Measured results](../work/laurel-wide/report.json) · [Earlier short commands](holly-short.md) · [Spell inventory](yew-spells.md)

This private trial brings the first spell row in Thomas’s tested formation to **42 of 42** names across the sequence of spell trials. The six additions use the supplied Steam names, Bold lettering, the original MP costs and three clear pixel columns before the exclamation mark. The gallery compares the same battle moments with the previous Japanese labels.

| SFC | Steam skill | Name | MP | Command cells | Speech cells | Left / right pixels |
| --- | ---: | --- | ---: | --- | --- | --- |
| B0 | 177 | Dragon's Descent | 18 | 4 → 7 | 4 → 6 | 10 / 10 |
| BE | 191 | Hypergravity | 9 | 3 → 5 | 3 → 4 | 8 / 9 |
| CB | 204 | Ray of Hope | 7 | 3 → 5 | 3 → 4 | 10 / 10 |
| CC | 205 | Parhelion | 11 | 2 → 4 | 2 → 2 | 4 / 4 |
| D1 | 210 | Lunar Mirror | 2 | 4 → 5 | 4 → 4 | 9 / 9 |
| D2 | 211 | Glamor Glow | 3 | 3 → 5 | 3 → 4 | 10 / 10 |

Margins measure the uninterrupted paper area, excluding two curved pixels at each end. Hypergravity occupies an odd number of columns, so its spare pixel goes on the right. Parhelion keeps its original speech window and has the tightest fit. All six command names begin at x32.

## Evidence and scope

The command tests substitute the selected spell at frame 10516 in a Mesen replay. They do not change the cartridge’s spell ownership or acquisition rules. Each spell has three comparisons with the centered parent.

* Opening stats retain 6 MP. Glamor Glow casts for 3 MP. Lunar Mirror is available but the party wins before Thomas acts. The four more expensive spells are disabled.
* Zero MP exercises the disabled row, its palette attributes, borders, numbers and selection cursor.
* For the announcement proof, the observer sets Thomas to 99/99 battle MP and both enemies to 999/999 battle HP. All six spells cast. No cost or outcome is supplied by the observer.

The 18 pairs matched for 19,610 samples of actor data and the random cursor. The verifier checks all seven announcements, the letter and outline masks, the exact cost panel, the staged tiles and 612 hardware display samples. It checks the disabled-row palette selection for the additional tiles individually. The 31,559 display-brightness writes match by frame, scanline, prior blanking state and value. The largest horizontal timing difference is 40 master clocks within vertical blank.

Dragon's Descent enters the command draw one frame later. Parhelion exits it one frame later. The command tiles reach VRAM on the same frames on both cartridges, 10577 for Parhelion and 10578 for the others. Dragon's Descent also reaches the speech text step one frame later. Both finish the punctuation on 11182 and upload the text on 11187. The observer samples the same absolute frame interval on both builds to distinguish internal work from a changed display.

The ordinary Squall replay retains its combat, inventory and event traces. Water of Life retains its command, action frames, damage, speech and 2,800 battle samples. Its final speech probes take 300 and 312 additional master clocks within the same frames. Snes9x matches all 18,347 army samples, 54,517 forest samples across eight extended item routes, and 104 forest screenshots. These checks cover the later roaming enemies as well. Other casters, formations and spell rows still need separate evidence. The six new spells were reached through temporary list substitutions.

## Cartridge changes

The parent is the centered Holly image `ce0c84a72a46709158264b6b5d53c98016c0838787e285737eb523ff37b69b3a`. The candidate is `945d77a4268d8397b46c9c4aa2563b3aaee0fdd6f38a559b281357ff970c8017`.

The reader checks the expanded mirror before using 5B:DA80–EF7F. It also checks the existing branches and padding at EA:0F61, 0F67, 0F6C–0F7E, 0FC9–0FCC, 0FDF, FF:E114, E130–E133, and the two spell exits at 5B:A023 and D519. The original FF:E140 entry, C2 combat calls, 54 and 55 reserved spans, and 5D menu bank stay intact. Restoring the recorded spans and recomputing checksums reproduces Holly byte for byte.

A broader trial hook changed roaming on several forest routes. The retained solution reuses the saved processor status and accumulator from the existing seven-cell dispatcher and reaches FF:E146 for the ordinary shorter commands. Dragon's Descent and Parhelion skip disposable Japanese glyphs under the replacement strip. The speech code verifies the nested return addresses, executes the game’s punctuation routine and places the complete centered strip over it. The wider speech windows skip the temporary Japanese lettering. Lunar Mirror and Parhelion retain that draw for timing.

## Recheck

Run `python3 -B -m unittest tests.test_laurel_wide tests.test_holly_short tests.test_larch_strips`. Capture-dependent tests need the local images and checkpoints.

```python
from tools import laurel_wide as m

base = m.CART.read_bytes()
image = m.apply(base)
print(m.verify(m.PAIR, base, image)["frames"])
print(m.verify_follow(m.PAIR))
m.gallery(m.PAIR, base, image, destination=m.ROOT)
```

For a fresh comparison, choose a new directory under `work/laurel-wide` and call `m.replay(folder, base, image)`, `m.follow(folder, image)`, `m.verify_follow(folder)` and `m.gallery(folder, base, image)`. The retained recordings are in `work/laurel-wide/final`. Earlier diagnostic images outside that directory are superseded.
