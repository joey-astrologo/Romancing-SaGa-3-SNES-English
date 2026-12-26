# Pidona workshop and Divine Order

[Rosehip comparison](../work/pidona-order/rose/index.html) · [Isolated study](../work/pidona-order/paired/index.html)

The group covers 26 Steam records in 13 scripts with 706 Latin markers. The Cumin tracker already counts 64550 in 510. The net contribution is **25 records and 12 scripts** when accepted. Scripts 50C and 511 are unchanged. The 64623 pause placeholder contributes no text.

| Event | Steam records | Evidence |
| --- | --- | --- |
| 50B | 64377, 64383 | Cold walk after recruiting Nora, then Cain’s forge menu |
| 50D–50F | 64415, 64420, 64427, 64440, 64442, 64444, 64446 | Assisted workshop states and four real menu selections |
| 510 | 64477, 64491, 64538, 64550, 64559, 64571, 64585, 64611 | Assisted ceremony, all eight interruption voices |
| 512, 513 | 64696, 64703 | Assisted Black and Herman paths into B49 |
| 514–517 | 64717, 64726, 64735, 64742 | Desk on the second cold walk, then both side rooms from its corridor checkpoint |
| 518 | 64751, 64772 | Cold priest visit plus eight assisted replies |
| 519 | 64810 | Assisted closed entrance |

## Layout and controls

The original Japanese boundaries, voice helpers and Steam cells are pinned. The compiler reflows each voice in Bold and preserves the native workshop choices and event controls around the text. The A9 cases follow the original protagonist byte, including Katarina 6 and Monika 7. Steam 64585 has identical male and female text. Steam 64415 retains “Nora. Please to meet ya.” for [editing review](editorial.md). The 519 sign keeps the native blank row and uses centered English ink from x85 to x169 inclusive in its 144-pixel window. See [spacing review](spacing-review.md).

Two controller walks begin from power-on as Katarina with Tatyana. East and west continue from frame 28320 on the Order walk. For the other 24 replays the recorder asserts the original values before changing flags once, on the first frame of a saved checkpoint. It sets workshop state at 27820, the closed-door flag before arrival at 25670, the ceremony and pirate state at 27866, or the extra reply at 28673. Each assisted speaker keeps Katarina’s overworld sprite. These checks prove branch selection and return behavior. They do not demonstrate a full pirate recruitment, every protagonist’s journey, or victory in the ensuing battle.

The added west-room and reply pages receive a tap at 29070 and 29400 respectively. Cain’s last page begins ten frames later to match the original workshop flag update. The ceremony retains its automatic shout and uses role-specific A presses around the reading pauses. Early fixed-tap experiments shifted the walk by several ticks for some male voices and changed the battle seed. Moving the final press from 30900 to 30899 on **both** recordings for Julian and Mikhail aligns the handoff after their shout adjustments. The early mismatches remain under `work/pidona-order/pilot`. The verified schedules match position, movement lock, clock, funds, RNG and party/flag hash on every frame of each matched pair. No image patch changes the timer, controls, or battle code.

## Reproduction

The original private comparison is Quince’s first 76f39297 reader against b65b7f79. That reader has a known EF timing difference, so it serves as the historical control only. Applying the identical overlay to the corrected 4c36eec3 reader yields 2e4c1e89. The full Rosehip 559cf439 recording includes the corrected reader, advisors and battle changes. Its 28 visits reproduce all 131,206 frame rows per side and all 247 isolated English images exactly. The checker compares 155 English renderings against generated white and selected red glyph pixels. It also checks every inserted marker, all 19 explicitly encoded pauses and CPU routing on the corrected reader.

The compiler writes only the thirteen slots, script runs within 4D:5800–5AF7, 5C10–5E47, 7968–822F and 9558–9A97 and their own bitmap bytes. The last script’s limit is 4D:9A96. The old 42:6CEE pilot data remains unchanged. The shared Quince allocator checks the original mirrors and avoids long references in the source and parent.

```sh
python3 -B -m unittest tests.test_pidona_order
```

For fresh recordings, change the output names below to unused directories. Capture cold visits before their continuations.

```python
from tools import pidona_order_check as c, rosehip
u, o = c.u, c.o
before = o.parent()
after = o.build(before)
root, final = o.ROOT / 'recheck', o.ROOT / 'joined-recheck'
for key in u.ALL:
    u.record(root, before, False, key)
    u.record(root, after, True, key)
    u.record(final, rosehip.read(), True, key)
c.qc.run.probe(root / 'bank', after)
print(c.verify(root))
print(c.joined(final, rosehip.read(), root))
print(c.qc.probes(rosehip.FINAL / 'bank', rosehip.SHA, o.event(before)['marks']))
(final / 'index.html').write_text(c.gallery(final, root, 'Rosehip'))
```
