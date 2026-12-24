# Yew follow-up for six battle spells

[54 paired screenshots](../work/yew-magic/pair/index.html) · [Results](../work/yew-magic/pair/report.json) · [All 42 spell measurements](yew-spells.md)

The private candidate adds the six names that fit the existing Wind Dart and Libation tile spans. On Thomas’s tested first turn this takes command and speech coverage from five to eleven spells. Every announcement uses the archive’s English name in Bold and keeps three clear pixel columns before the native exclamation mark. The original command frames, costs and availability colors stay in place.

| SFC slot | Steam skills ID | Name | Command cells | MP spent in display test | Opening stats with assisted selection |
| --- | ---: | --- | ---: | ---: | --- |
| B4 | 181 | Feather Seal | 7 | 3 | Enemies defeated first |
| BA | 187 | Tremor | 4 | 4 | Enemies defeated first |
| BB | 188 | Stoneskin | 7 | 3 | 6 → 3 |
| C5 | 198 | Hasten Time | 7 | 99 | 6 → 0 |
| CD | 206 | Shadow Bolt | 7 | 1 | 6 → 5 |
| D0 | 209 | Lunar Light | 7 | 5 | Enemies defeated first |

## What the tests establish

The observer loads each cartridge’s own Thomas checkpoint at frame 10400 and substitutes a single temporary spell selection at 10516. The opening-stat test uses six MP. The zero-MP test covers the disabled panel, including the outline and border. The display test gives Thomas 99 battle MP and both enemies 999 HP so all six casts can be observed. Those values are confined to the fixtures. This establishes the measured command position on the assisted routes. It does not establish natural acquisition, healing magnitude, other casters or every formation.

All 18 pairs matched on 17,715 sampled battle frames. Comparisons cover 7E:2000–24FF and 7E:0914–0915 on every frame, the native MP trajectory, actor, command, frame and register returns. The verifier checks both disabled gray shades, fully drawn letters, neighboring numbers, nine speech screenshots and the exact edited rows inside 12 KiB staging snapshots. It also checks the complete direct page except the two [interrupt return bytes](enemy-spruce.md) at 09FA–09FB, whose before and after values are pinned individually for the eight shifted pairs.

The earlier five spells retained 14,000 matching samples. The separate Snes9x checks matched all 18,347 army samples and the full eight item traces, including the later roaming, 54,517 samples and 104 screenshots.

## Hasten Time

Both the first long-copy reader and a faster straight-line version changed the sampled random cursor at frame 10577. The cast then occurred 80 frames later. Those versions were rejected.

The final seven-cell path recognizes FD:2F72 after the two Cedar boss checks fail. It requires the observed actor, formation, first command row and technique record class. The first disposable Japanese glyph is skipped before staging, and the temporary origin is moved by one native cell. The renderer therefore still finishes at its normal right edge. The pointer, origin, count and X register are restored before the previous command code resumes. The test also checks A and Y. The two active branches now both reach the call at 11182 and show the name at 11201. Hasten Time spends all available MP in the two tested cases. With zero MP, the native game displays a dim command.

## Storage and offline verification

Source Yew is `f98767d2510cf071ef2e0f91800794ebf22fa073b79fd8ddf8cc0aac07d1e05c`. The private candidate is `78da67eef17212e10b972215e64000c77c85b7b625da02ec5ea6cb50df44aed7`. The builder checks the complete Yew hash, the local Steam records, the previous assembly, the unchanged mirror from 5B:6300–9FFF and the original Japanese 160-byte allocation used by Cedar. Its nine-byte fallback lives inside Cedar’s assembled padding at EA:0F5D–0F65. The redirection changes the existing displacement at EA:0F00. The two previous action handlers use their own padding to reach 5B:6300–785F. The item code remains untouched.

Run `python3 -B -m unittest tests.test_yew_magic tests.test_yew_spells`. Local private rechecks use the following calls.

```python
from tools import yew_magic as m

base = m.CART.read_bytes()
image = m.apply(base)
print(m.verify(m.ROOT / "pair", base, image))
print(m.verify_follow(m.ROOT))
```

For fresh recordings choose a new directory under `work/yew-magic` and run `m.replay(folder / "pair", base, image)`, `m.gallery(folder / "pair", base, image)`, then `m.follow(folder, image)` and `m.verify_follow(folder)`. The earlier Yew action captures supply the control checkpoint and the independent five-spell comparison.
