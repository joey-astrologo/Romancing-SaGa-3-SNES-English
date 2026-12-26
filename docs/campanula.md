# Campanula • Julian’s Longsword

[Paired Snes9x captures](../work/campanula/ordered/index.html) · [Mesen and Snes9x results](../work/campanula/ordered/results.json) · [Dianthus](dianthus.md) · [Earlier Caper experiment](caper.md)

Thomas’s walk opens Julian’s five-cell sword list 18 times. Two more rows now use the exact local Steam skill titles on all 18 appearances. The builder checks both Japanese strings, English matches, source offsets and the ten original bytes against the local archive.

| Row | FD source | Skill | Japanese | English | Clear left / right |
| --- | --- | --- | --- | --- | --- |
| 3 | 2874 | 18 | 失礼剣 | Brusque Slice | 3 / 8 px |
| 4 | 286A | 17 | かすみ二段 | Artful Slash | 3 / 16 px |

The 82-pixel strip runs from x30 to x111. Both Bold labels begin at x33. I kept the existing left alignment for final polish. Neither label needs a shorter form or a change to the WP cost area. Four-cell layouts remain separate work.

## Reader and earlier regressions

Use **tools.campanula_order.apply** on Dianthus. The standalone SHA-256 is `b07f132bd41e0f50c7b6767e85b7e5f65047625cb822581912be9ac035f06b37`. The code validates both entry contexts, the source bank, pointer, position, length and width. The actor can vary. The low event byte selects the earlier reader above $4A, and the fourth row also stays with the earlier reader for $3C and $4A. The two special event branches still check their full event IDs. The B-button restoration follows the same eligibility rules.

There are 17 disjoint edits totaling 1,335 bytes plus normal checksum handling. D9:E50B–E52E and ED:6270–62AC / 62B0–633C carry the initial split and earlier continuations. The affected 68 readers are at C206, C27B, C2CB, C2D8 and C300. Two previously empty restoration slots at 68:6BD4 and 68:6BE8 lead through 6D:821A. Code and the two 352-byte strips fit in 6A:9A00–9E7F. The guards check original reader hashes, spare bytes, mirrors where applicable, direct references and the live field directory.

Three earlier trials are excluded. A truncated copy of Aim’s long jump lost the bank byte at frame 161247. A regression test now checks the whole copied continuation through the 6D bank. The event-only reader `a75f47e2` changed Khalid’s third-row Artful Slash in B44, starting at frame 52746, and his later B49 transition diverged. The row-only reader `0532b60e` changed an earlier fourth-row request in 84E on Thomas’s route at 16055 and the first party difference appeared at 80950. The combined split keeps those earlier paths. The two simpler modules are retained to reproduce the diagnosis.

## Coverage

* Snes9x compares 169,771 controller frames from power-on. All inputs, events, positions, money, random and party samples agree. The whole-memory digests differ on 529 samples bounded by the 18 menu draws. Nineteen full-run CPU checkpoints agree. The comparison checks the exact differing intervals and inspects work RAM and in-progress draw state at sampled points. Eight isolated transfer bytes rejoin on the next tick.
* Eighteen ordinary clips and three controller forks compare 2,455 video frames. The only visible changes are the two expected masks on 1,382 frames. The forks test Defend, Flee and B on both rows at 60- and 16-frame spacing, then switching weapons away and back and reversing shortcut order. Moving panels are checked through the clipped 32-, 64- and 96-pixel steps. Intermediate CPU phase can differ during the draws.
* Sarah and Ellen each match for 65,001 frames including whole-memory hashes, two save states and the final picture. Khalid’s separate full cold recording matches the Dianthus reference file for file except for the cartridge digest.
* Mesen uses 51 assisted initial requests and 72 assisted B restores. Each group translates eight eligible requests. For all 123 pairs the verifier checks the source, registers, stack, frame and entire 5,120-byte command staging area. Initial natural examples finish 8 and 38 master clocks earlier on the same scanline. Natural restores add 614 and 852 clocks, crossing at most one scanline. The report pins each measured shift, including invalid and alternate-owner probes. No frame changes. Earlier B44 and B49 third-row initial draws retain their clocks.

## Local reproduction

Use a fresh private directory for each recording. The default controller tape and shots come from Dianthus. Pass a replacement tape and shots together for a compatible combined image.

```python
from tools import campanula_order as patch, campanula_run as u, campanula_check as j
from tools import fennel_rows
base = u.parent.read()
trial = patch.apply(base)
root = u.ROOT / 'repeat'
u.record(root, base, trial)
u.assisted(root / 'probes', base, trial)
fennel_rows.capture(root / 'khalid', trial)
j.publish(root, base, trial)
report = j.verify(root, base, trial)
assert j.render(root, report) == (root / 'index.html').read_text()
```

Run `PYTHONPATH=. python3 -B -m unittest tests.test_campanula` to recheck the retained standalone recordings, rejected prototypes, guards and HTML.
