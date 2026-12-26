# Orchid · two spoken attacks

[Before and after](../work/orchid/final/index.html) · [Measurements](../work/orchid/final/results.json) · [Builder](../tools/orchid.py) · [Tests](../tests/test_orchid.py)

This private Peony follow-up uses the existing Bold font and the Steam names in skill slots 97 and 17. The checked 8 MiB image has SHA-256 `56a51c759e6b7166cd17249e84ca5adcb1f7faff31eb2b7eefeab8d000d22080`. The public release and hardware status have not changed.

| Skill | Source | Actor | Origin | Width | Appearances | Frames each | Clear margins |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Snake Shot | FD:2B8A | 155B | 130F | 10 | 7 | 32 | 34 / 34 |
| Artful Slash | FD:286A | 154C | 0712 | 7 | 5 | 33 | 17 / 18 |

The existing Dill reader checks one fewer bit before dispatch. After the old cases, the guard at 5E:DEA0 requires the native C2:CC1A caller, source, bank, actor, origin and width. Two rows of tiles from 68:9D00 or 68:A000 replace the spoken title. The English punctuation uses the original mark three clear pixels after the final letter. Snake Shot’s last tile overlaps the bubble edge, so its bit pattern includes the border.

## Evidence

* Two 30,977-frame cold boots agree on every logged field except the full work RAM hash. This includes the button inputs, RNG cursor, money, event positions and party hash. Both reach victory at 30,240 and rejoin B59. The checkpoint at 21,790 is identical. Replaying it produces the same observations and sample images as each respective cold boot.
* All 8,449 paired battle images are checked. On 389 changed frames a pixel comparison reconstructs the expected title from the font and the original ink colors. The other 8,060 images match exactly. The video log uses the input tick. A cold screenshot numbered N shows the result of tick N−1.
* The full RAM stream differs at 6,431 of 9,187 samples. Both traces are pinned. Above the low 8 KiB, differences outside the title strips occur at eleven isolated samples, including scene transfers. Each affected address agrees on the next sample. At 30,976 only stack bytes 1F72–1F75 differ. The separate video callback sees 451 differences in the staging digest. The two observers sample at different times.
* The first wait settings changed the RNG cursor and party hash and were rejected. The Mesen tests place each draw at the native caller in an existing battle. Both final draws finish at the original master clock with matching registers and only the intended buffer changes. Three earlier announcements match throughout. Six deliberately incorrect actor, origin or width cases fall back with 670–848 additional master clocks. Two invalid banks stop at the fallback entry, before the original reader could interpret the invalid data. These controlled tests do not cover every possible party.
* The 34,700-frame Pidona walk and 76,480-frame Khalid run agree with Peony. The enemy name panels and final message remain separate work.

## Reproduction

Run from the workspace root with local Peony evidence, ROM, database, assembler and both emulators available.

```sh
python3 -B -m tools.orchid_check
python3 -B -m unittest tests.test_orchid tests.test_peony tests.test_dill_actions tests.test_cumin_progress
```

To record fresh evidence choose an unused output directory. Recording never replaces the reference captures.

```python
from tools import orchid, orchid_check
root = orchid.ROOT / 'repeat'
orchid.record(root)
results = orchid_check.verify(root)
```
