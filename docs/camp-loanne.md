# The Loanne messenger speech

[Compare the screenshots](../work/camp-loanne-review.html) · [Builder and replay](../tools/camp_loanne.py) · [Renderer](../asm/camp_loanne.asm) · [Tests](../tests/test_camp_loanne.py)

The separate trial adds Steam line 61108 to Names, following [the Tornado speech](camp-trial.md) in war-camp event `852`. The first row uses the entire 224-pixel budget. The game wraps automatically after “send”. The Steam line break after “messenger.” is explicit. The fourth row stays blank.

| Row | Width including outline | 16-pixel blocks |
| --- | ---: | ---: |
| Once Loanne has been secured, I will send | 224 | 14 |
| a messenger. | 69 | 5 |
| I trust you'll not fail me. | 131 | 9 |

## Live place lookup

The script still executes `3B 08` at `ED:69F6`. It looks up the location in slot 8 and expands `AC 82 E5 98` in WRAM. The four original spelling draws display the first 64 pixels of the translated row, including “Once” and most of “Loanne”. The next marker draws the remainder of the crossing letter with its outline. This preserves the location command and its timing.

The renderer checks the WRAM path, depth, event, saved cursor, script limit, buffer length, spelling and glyph position. Only this location in this sentence has prepared tiles. A different place or spelling would need a new layout. The builder rejects altered source text, a changed spelling or a different slot. The CPU keeps the native fallback for an unmatched lookup.

A first implementation added work to every first-level name call. On Julian’s route the first cursor difference appeared at frame 25,045 after Garuda. The final build redirects only the existing non-`FC` branch at `FA:5B21` through a four-byte jump at `FA:5B00`. Calls from bank `FC` keep their instruction sequence. The new code and masks fit in `E1:5E00–5FFF`.

## Script space

Only 35 bytes remained in the ED pool. The extension uses 88. Moving the final 66-byte script `8F2` to E1 makes room for the edited page and leaves 13 bytes in ED. Fourteen intervening scripts move by 88 bytes. Each moved script retains all original bytes, and the directory and marker bitmap follow the new positions.

| Pool | Used of 8,192 bytes | Free | English markers |
| --- | ---: | ---: | ---: |
| E1 | 8,037 | 155 | 430 |
| ED | 8,179 | 13 | 421 |
| EF | 8,011 | 181 | 347 |

The result has 52 selected scripts, 99 ordinary passages and two mixed speeches with live lookups. The location adds 24 markers. Its four WRAM draws, 24 markers and one newline use the same number of dispatches as the original. A CPU sweep checks all 3,072 event IDs, all 24,576 pool positions and 16,390 negative controls.

## Paired verification

Names `fe17eff2…` is the control. The trial is `e0bc7af7…`. Snes9x starts from blank FF saves and receives controller inputs only. Both Julian schedules, including the later button press in the following scene, keep the original timing.

| Route | Location lookup | Input wait begins | Wait ends |
| --- | ---: | ---: | ---: |
| Mikhail | 7,322 | 7,353 | 7,381 |
| Khalid | 24,392 | 24,423 | 24,451 |
| Julian, both schedules | 26,642 | 26,673 | 26,701 |

All 71,020 paired frame records match after mapping the moved script positions. The comparison includes the active event, map, position, cursor, script end and active flag. Of 43 screenshot pairs, 39 are byte-identical. In the remaining four only the edited text area differs. Each contains the expected 1,802 white pixels at (16, 15).

The assisted Mesen replay redirects an interaction in Katarina’s room to `852`. Here the same speech appears lower, at (16, 111). The place command runs on frame 13,483, the four expanded glyphs on 13,484–13,487 and the return on 13,488. Input waits from 13,514 until 13,662. The window closes at 13,679. The verifier compares the exact tile map and patterns from frame 13,526, every executed instruction in the recorded call trace, the saved return addresses, supplies and the later [Monika name cases](camp-guard.md). The two name edits apply only to Monika. Loanne follows the standard location lookup in every replay.

## Reproduce

```sh
python3 -m unittest tests.test_camp_loanne tests.test_camp_guard
python3 -m tools.camp_loanne
python3 -m tools.camp_loanne --recheck work/camp-loanne2
```

A fresh run prints a new directory under `work`. Use that directory for later rechecks. The gallery links local screenshots. The builder returns the standard six values without replacing any preview. Use `camp_loanne.build(names)`, `camp_loanne.cursor_map(trial)` and `camp_loanne.run_variant(root, names, trial)` for integration. Recheck with `camp_loanne.verify(root, names, trial)`. The live speech is stored under `events["852"]["place"]`. The ordinary passage inventory remains at 99.
