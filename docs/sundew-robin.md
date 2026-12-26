# Robin’s speech in Yarmouth

[Thirteen paired captures](../work/sundew-robin/aligned/index.html) · [Frame and clock checks](../work/sundew-robin/aligned/results.json) · [Earlier title and speech study](verbena-speed.md)

The independent trial on Sundew `3c8607d7` gives Robin three English battle calls. The local archive and the original ten-byte records agree on the Japanese skill identities. The text uses each matching Steam name. The Japanese exclamation point retains its shape and sits three blank pixels after the name. The player can reach these through ordinary controller choices in the fight with Warbat. The upper Lightspeed title remains as it appeared on Sundew.

| Steam name | Source | Skill slot | Origin | Ink margins | Observed calls |
|---|---|---:|---|---|---:|
| Feint | FD:2B62 | 93 | 1312 | 36 / 36 | 7 |
| Piercing Lightning | FD:2B94 | 98 | 130E | 23 / 23 | 4 |
| Screwdriver | FD:2BA8 | 100 | 130D | 46 / 46 | 2 |

All three require event 0B3C, speaker 155B, original call site C2:CC1A, source bank FD and the corresponding origin and cell count. The existing command list, bubbles, menus, skills and damage code stay in place. The two long names preserve the right edge bits in their final tiles. The call to the original mark service remains in bank 5E. No new game variables are needed.

## Why the dispatch changed

The [initial overlay](verbena-speed.md) broadened the fast speech filter. It also made some native calls wait longer for rejection. Three existing Khalid palace tapes exposed changes even though all pictures were identical. The rejected standalone image `080c2ac7` and the joined `4d5f1b84` are both retained as negative controls. The tests require their original differences.

| Tape | First RAM digest change | Changed frames | Additional battle-buffer hash changes |
|---|---:|---:|---:|
| second | 66,745 | 863 | 5 from 66,744 |
| before | 67,654 | 356 | 0 |
| after | 68,794 | 460 | 0 |

The first request is Feint from actor 154C. The other two use FD:29C8 from actor 155B. All three are in event 0B4A. Original video, party, combatants and random cursor agree. The corrected reader restores each of the three complete traces and the two unaffected tapes.

The earlier two-move trial on Marigold is independently reproducible through `tools.marigold_robin.apply(marigold.read())` with SHA-256 `2f53a43b36e99005453f87ef704384deaed089427068e0c1923745b5d4d08987`. It leaves Piercing Lightning Japanese. The optional `three=True` prototype widens the mask and is retained only for timing investigation. It added 320 master clocks to the Cross Slash probe. The Sundew overlay uses neither that wider filter nor additional FastROM space.

## How the revised paths stay aligned

- The original D411 filter remains intact. Cross Slash at FD:287E keeps its native path. In the late dispatch, 5E:DEA9 routes to 5E:DE7B. For a different map, the code accounts for the original unsuccessful 287E comparison and redundant REP before entering the shared 16-bit accumulator and status restore at D9:E57A. The reader has an explicit 287E exception.
- Piercing Lightning needs an earlier check. EA:0F8A branches to EA:0FC5 with the source still in the accumulator. The new comparison and taken branch at 5E:F8F0 cost the 46 master clocks previously spent restoring the accumulator there. A hit passes through two NOPs to the event check at 5E:DE80. An unrelated event returns on the original clock.
- The old EA:0FC1 entrance now has only the Doppelslasher rejection cases. They restore the known 28CE pointer via 5E:F8FB. Water of Life and the generic exit at 5B:5431 instead use the original direct-page load and a balanced branch. REP clears Z, so BEQ cannot be taken. Six bytes came from zero padding checked against the assembled Water of Life reader. The first tile starts at 5B:5440.
- Other storage includes 5E:DE70–76, 5E:DE7B–8E, 5E:DE91–94, 5E:F8F0–FF and guarded code and masks in 6D:B210–BB8F. The apparent long operand targeting 5E:DE90 remains clear. Checks pin the caller bytes, mirror contents, adjacent graphics and known references and exclude event allocations.

## Replay evidence and limits

Both sides of the ordinary 54,350-frame power-on replay match byte for byte on recorded state. Seven continuations from frame 50,240 include ordinary play, idle, returns from Defend and alternative command choices. The Robin, Feint and Piercing Lightning tapes show 64, 224 and 128 changed pictures. The extra 64 frames on the Robin tape are two Piercing Lightning calls. All thirteen bubbles last exactly 32 frames. The pixel comparison reconstructs each changed picture from the control and the Bold glyphs. The 24 selected CPU samples and all outcome fields agree. Temporary RAM hashes differ in the speech buffers and stack.

A separate Mesen fixture uses 43 assisted requests. Six previously translated calls and eighteen supplemental checks, including Cross Slash, Water of Life, Doppelslasher and their rejection paths, preserve the observed return clocks and buffers. The active Feint, Piercing Lightning and Screwdriver calls change by +12, −8 and +2 master clocks on the same scanlines. Other owner, map, width, source bank and position experiments confirm rejection. Six synthetic rejections return one scanline later in the same frame. The longest measured rejection adds 1,006 master clocks. Invalid bank requests stop at the native fallback before drawing invalid data.

Five previous palace tapes agree on all sampled state and pictures. On the three formerly divergent tapes, 27 additional paired checkpoints agree on CPU/register samples and every byte of 128 KiB of work RAM. The evidence is specific to the tested software cores and routes. Other owners, events and formations can still render Japanese.

## Rechecking

The verified Sundew trial SHA-256 is `65fbaebab383c8511da884187d8578673210cd545d431fe7a2a1801d591c56c9`. Use empty destinations for new captures.

```python
from tools import sundew_robin as v, sundew_robin_check as c
base = v.u.read()
trial = v.apply(base)
# Fresh captures only
# v.record(v.FINAL, base, trial)
# v.positions(v.ROOT / 'phases', base, trial)
proof = c.publish()
assert c.positions() == 27
```

For a combined study, pass `root, base, trial` to `record` and `publish` and supply `parent=folder` to `publish` where `folder/routes/narcissus` contains the matching control captures. Verify independent phase runs with `c.positions(phases, base, trial, palace=root/'palace')`. The two frozen video and state digests can be supplied via `pins` when a verified control changes. Run the focused tests with `PYTHONPATH=. python3 -B -m unittest tests.test_verbena_speed tests.test_marigold_robin tests.test_sundew_robin`.
