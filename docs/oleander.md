# Oleander — Yarmouth battle commands

[Primrose comparisons](../work/oleander/aligned/index.html) · [Independent comparisons](../work/oleander/study/index.html) · [Return clocks](../work/oleander/aligned/checks.json)

This private cartridge translates five command rows in Robin’s first backup battle. Souffle uses Fleuret. Robin has Rapier, Feint, Matador and Piercing Lightning. The player can press L to show Defend and B to bring an individual command back. Both redraws use the same Steam names. The characters, attacks, party order, costs, cursor and window widths stay in their original positions.

The source offset, raw record, Japanese archive match, Steam category and ID, and English text are checked in the local database. Each name uses the existing Bold glyphs, outline and left rail. Ink starts at the same point as in the palace. Piercing Lightning fits the nine-cell panel with its original word space. No abbreviation or spacing override was needed.

| Command | Native pointer | Steam slot | Actor | Origin | Width in cells |
| --- | --- | --- | --- | --- | --- |
| Fleuret | FD:0400 | Item 48 | 154C | 0404 | 4 |
| Rapier | FD:0408 | Item 49 | 155B | 0404 | 9 |
| Feint | FD:2B62 | Skill 93 | 155B | 0604 | 9 |
| Matador | FD:2B9E | Skill 99 | 155B | 0804 | 9 |
| Piercing Lightning | FD:2B94 | Skill 98 | 155B | 0A04 | 9 |

The headers for Souffle and Robin, the red Warbat target, the lower Warbat name, Poison Fangs and the mid-action Lightspeed announcement still display Japanese. Examples from the controller run appear at the bottom of the gallery. The same recording ends in a defeat. A victory and other possible party configurations remain unproven.

## Layout and guards

C2:380F points at a copy of the preceding item reader at 68:C200. Non-FD sources and first-row techniques take the previous handler directly, including Punch. Both entry sizes for the other rows have their own clock-balanced event checks. The new path requires B3C, an FD source, matching pointer, actor, origin, panel width and record length. The original event B4A rejoins the existing palace path. The Feint mask is shared with the palace, where the same text has a different owner and origin. The other four masks occupy 68:8360–845F, 9560–969F, C340–C57F and C5A0–C6DF. The row reader and records use 68:8210–82AE and 8300–835E.

The cancellation reader needs a reachable branch from 68:7219. The original 256-word palace table moves intact from 68:7000 to 68:8000 and the operand at 68:8626 selects the new table. The old span holds the new Yarmouth lookup, cancellation reader and a three-byte jump at 71FD. The original lookup’s direct long reference is checked before relocation. Four formerly empty cancellation indices, 00, 08, 94 and 9E, now select an unrelated FD:03F0 record when checking B4A. The original full pointer check rejects them there. Feint keeps its existing cancellation index. The other event branch compares the full B3C event and checks the Yarmouth-specific lookup. Separate waits are stored at 68:6F00–6F5E. The builder verifies original mirrored bytes, direct long references, event-directory overlap, existing code and source records before use.

## Evidence

* Narcissus on Lobelia `a6e5a6df0aa92571015195c4fe0823ae276929bb73388e936b1e783af932dd23` produced `f8ca1231d96547e7cae8aaa680001d65dfa348c3d2956d9e52f94dd315c168a0`.
* Primrose `2efd2de3668996806e56b911de04b3b2af9b7a8ba8dcd328f4201b65e27e0a26` produced `04bb364190dc8378f32ca6e8a099efcb60dc36c8608931b7a93d1f577b26d963`.
* Both Snes9x comparisons use 54,350 controller frames from power-on. The same commands play through the defeat and startup logo. Party and event fields, inputs, random cursor and outcomes match throughout. The full RAM hash differs on 1,448 samples between frames 50,399 and 52,724. An earlier trial changed a tile clear and the graphics transfer after reset. Keeping Punch on the original reader and adjusting the Fleuret delay restored these samples exactly, including full RAM at 54,126, 54,132 and 54,202–54,217.
* Each cold pair is accompanied by video from its own frame-50,240 checkpoints. The ordinary input and two L/B branches cover 8,005 paired video frames. Fifty ordinary frames, 149 on the Souffle branch and 703 on the Robin branch differ. Every changed strip has the expected English ink and outline and the surrounding image stays identical. Both parents produce the same pinned recordings.
* On the Primrose overlay, 87 assisted Mesen pairs compare 5,120 bytes of tile staging, source parameters, register results, stack pointer and clocks. The five initial commands and five restorations return on the same frames and scanlines within 50 and 60 master clocks respectively. The ordinary draw has a different scratch accumulator as in earlier command readers, with the same zero low byte after processing. The cancellation restores the original accumulator. Negative inputs stay within one scanline and 1,108 master clocks. Unrelated probes include both earlier palace readers, a narrow command, the two special item paths and the prior Feint position.
* The Primrose overlay retained ten earlier palace recordings including both cold routes and the Jasmine and Narcissus B returns. The Pidona workshop passed all twelve cases and 97 panels. These checks do not establish every encounter or hardware behavior.

## Recheck

Use `PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_oleander.py'` for the focused tests. To repeat the captures from the project root in a fresh directory use the following calls.

```python
from tools import oleander_check as c, oleander_routes, primrose

base = primrose.read()
root = c.run.ROOT / 'recheck'
trial = c.q.apply(base)
c.run.record(root, base)
c.publish(root, base)
c.draw.record(root / 'probes', base, trial)
oleander_routes.capture(root / 'routes', trial)
c.full(root)
```

For the first parent use `base = c.run.parent()` and stop after `c.publish(root, base)`. Use `tools.oleander_cancel.edits(base)` for the complete sorted patch list. The standalone main-draw reader lacks the B restoration.
