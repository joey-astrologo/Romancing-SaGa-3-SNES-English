# The royal audience after Loanne

[Paired captures and edited names](../work/throne-return/evidence/index.html) · [Measurements](../work/throne-return/evidence/results.json) · [Spacing comparison](../work/throne-return/spacing.html)

Mikhail opens event B59 after the throne fight. The trial translates Steam records 71547, 71558, 71562, 71566, 71570 and 71575 word for word. The five timed names are still live. Steam’s Japanese text and the original name commands, joined with the five native `2B 10` delays, match one 99-byte span at FC:CAA6. The code infers the missing glyph mapping for 局 from 難局 in this same passage. The complete Japanese and English records and the parent script have independent digest checks.

The approved flush-left version starts “and Sarah.” at the same column as the other names. The final part of the **d** shares a 16-pixel cell with the beginning of the name. The name starts six pixels into that cell, leaving five clear pixels between words. A one-letter keyboard name can put the period into the next cell. An extra lookup handles that case only. Default Sarah and longer English edits skip it. All five original timed holds remain 36 frames each.

## Controller evidence

The two Snes9x runs start at power-on as Khalid. Both follow the verified Laurel palace route and 861 throne fight through the win at frame 71,860. They use identical five-frame A taps at 72,230, 72,570, 74,000 and 74,200 once the audience begins.

| Milestone | Parent | English |
|---|---:|---:|
| B59 entry | 71,902 | 71,902 |
| First pause begins | 72,092 | 72,104 |
| Khalid appears in the name buffer | 72,236 | 72,235 |
| Thomas | 72,280 | 72,279 |
| Julian | 72,324 | 72,323 |
| Ellen | 72,368 | 72,367 |
| Sarah | 72,411 | 72,411 |
| Second pause begins | 72,478 | 72,477 |
| Original continuation resumes | 72,571 | 72,571 |
| B37 | 74,459 | 74,459 |
| B5F | 74,656 | 74,656 |
| B6A | 74,801 | 74,801 |

All 6,684 boss video callbacks, party and combat records agree. The earlier forest and campaign traces, checkpoint and 20,273 pre-audience field records match exactly. Across 23,451 field records the map, coordinates, event, activity, party, player name and random cursor agree. Overall WRAM differs during and after the address. From frame 72,571 all 2,509 remaining samples agree on the recorded dialogue control flow after accounting for the relocated B59 cursor and limit. The two later pauses, Thomas’s already-translated reply, the reward and the next Japanese prompt have identical screenshots.

The gallery also covers nine assisted cases. A checkpoint immediately before the address supplies an English keyboard name and the corresponding player slot. The seven frames per case include retained rows, scrolling, commas and the final period. Every foreground pixel matches the Bold rasterizer. Sarah is checked as W, I, Jo, Luna and eight W’s. Four more cases exercise the other slots. These edits stop at the second pause and do not demonstrate natural play as those characters. Legacy edited kana names, every possible input schedule, other paths into B59, hardware and the later untranslated speeches are outside this check. Steam 71589 starts the next Japanese passage.

## Integration

The parent is Laurel plus 861, SHA-256 `72f051fe0dbe5e02c8f1cc6cff0d9067823522d0fd48ec538d5780491227b3b5`. The standalone output is `06fd38e0502eebc37897e9b2ab00a67f9db82c8ad0052c68058f2e5733f11b64`. The saved cartridge and evidence live in `work/throne-return/evidence`.

| Inclusive address | Purpose |
|---|---|
| 41:38BD–38C1 | B59 directory slot |
| 54:1A45–1A82 | 65 new Latin markers and 12 carried forward |
| 54:212C–212F | WRAM name fallback |
| 54:2337–233A | Keyboard punctuation fallback |
| 54:243C–243F | Keyboard prefix after clearing the cell |
| 55:5200–58BB | B59 copy with the revised opening |
| 55:6000–61C7 | Name, punctuation and prefix guards |
| 55:6200–6247 | Guard table |
| 55:6300–677F | Name and prefix masks |

The builder checks the unused bank 55 mirror, zero bitmap region, original directory slot and all three hook sites. The old copy at 43:6000 and its bits remain intact. Only the first speech changes inside the new copy. The retained tail begins at 55:537F. The directory and CPU marker fixtures exercise all 3,072 event lookups and 229,379 dispatch samples, covering 1,662 unchanged bank 53 hits, 77 bank 55 hits, excluded bank 53 mode 16 and the neighboring banks. The marker fixture does not test mode 16 separately in bank 55. The added fallback checks can cost cycles on other edited-name routes, so a combined build should replay those routes separately.

Use the following from the repository root. The first command checks the saved captures. To record new evidence call `t.record(t.ROOT / "fresh", base, image)` with a new output directory.

```sh
python3 -B - <<'PY'
from tools import throne_return as t
base = t.SOURCE.read_bytes()
image = t.build(base)
assert t.r.sha(image) == t.SHA
print(t.verify(t.ROOT / "evidence", base, image)["routing"])
PY
python3 -B -m unittest discover -s tests -p test_throne_return.py
```

For another compatible build, apply `t.AREAS` from this pinned parent and trial with the existing guarded overlay helper, then recalculate the checksum. Require unchanged preimages for every interval. Use `t.probes(root, combined)` and `t.verify_probes(root, combined_parent, combined)` in a fresh directory for the actual selector and marker checks. The latter expects the same 1,662 bank 53 markers. For independent playback use `t.capture(folder, combined, candidate=combined_sha)` and `t.verify_pair(root, t.compile_event(base), control=control_sha, candidate=combined_sha)` with paired folders named `control` and `trial`. Only the standalone build is pinned here.
