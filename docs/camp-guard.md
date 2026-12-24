# Guard Monika with your life

[Open the paired captures](../work/camp-guard-review.html) · [Builder and replay](../tools/camp_guard.py) · [Tests](../tests/test_camp_guard.py)

Steam line 61185 is the character substitution in war-camp event `853`. The earlier follow-up to 61099, line 61108, uses `*place $08` for Loanne and remains in Japanese. The new page uses `*NPCname $06` for Monika. The Steam wording spans two rows in the upper 144 × 48 window. Julian’s “Good luck.” reply remains in the lower window.

## How the name stays live

The script retains the game’s `4A 06` lookup between two Bold draws for “Guard” and the newline before the five draws for “with your life.” The interpreter saves its return at depth two while it reads the name in WRAM. [The renderer](../asm/camp_guard.asm) accepts the three-byte spelling `A4 97 87` only at event `853`, saved cursor `EF:7489`, limit `761D`, buffer end `D570` and a matching position inside the expansion. Each original character draws one 16 × 16 block of the Bold name. Edited Japanese names use the game’s normal glyphs. The standalone trial has no English keyboard.

The jump at `FA:5B3C` handles the relocated script and routes the existing `FC` check back to the previous code. The routine and 192 bytes of masks fit within `ED:CE80–CFFF`. Event `853` grows 26 bytes and shifts nine subsequent scripts by 26 bytes inside bank `EF`. Each moved script is checked byte for byte. The three script pools contain 7,971, 8,157 and 8,011 bytes of 8,192 each. The image has 52 selected scripts, 99 ordinary passages and one mixed speech. The CPU sweep checks all 3,072 selectors and 24,576 script positions, including 1,174 English markers, plus 16,390 negative controls.

## Paired results

The control is Commands `473f6078…` and the separate trial is `36df6084…`. Four controller-only Snes9x comparisons cover Mikhail, Khalid, Julian and Julian with a later A pulse in the following scene. Each boots with blank FF saves. The 71,020 paired samples agree on event, map, position and active flag. The comparison also checks script cursors, accounting for relocation and the extra draws. Of 43 screenshots, 41 are byte-identical. Only Julian’s two frame 26,965 captures differ. Each contains exactly 705 expected white pixels in the upper text area with every pixel outside it unchanged.

The lower reply on line 61192 starts two frames later. The full Steam wording costs two additional dispatches. The input wait starts two frames later. Both tested Julian schedules still close on the same frame, and both Mesen name lengths leave their pauses on the same frame. An input confined to the first two frames of the earlier wait could behave differently.

| Route | Commands wait | Trial wait | First frame after wait |
| --- | ---: | ---: | ---: |
| Snes9x Julian, both schedules | 26,944 | 26,946 | 26,971 |
| Mesen default | 14,054 | 14,056 | 14,202 |
| Mesen edited third character | 14,054 | 14,056 | 14,202 |
| Mesen eight characters | 14,059 | 14,061 | 14,202 |

The [assisted Mesen fixture](../tests/mesen/camp_guard.lua) redirects interaction `406` in Katarina’s room to event `852`, which grants supplies and calls `853`. It checks the inventory, nested return and the frame each event starts. In both edited cases the fixture temporarily sets the active actor and name for the lookup, then restores both before the first glyph. One name changes only the last byte to `88`. The other starts with the exact default and uses all eight bytes. Both use native glyphs throughout, checked against the control at the new position. The long name fills the first row and advances the suffix to the third. All top and reply tile patterns are checked twelve frames into the wait. These probes exercise fallback through the actual interpreter without claiming a Monika playthrough or exhaustive keyboard coverage.

The combined player-names candidate `fe17eff2…` also passed all four controller comparisons, three assisted scenarios and both CPU sweeps against Commands. These checks cover the normal Monika spelling and two Japanese edits. The Latin input path has separate tests.

## Reproduce

```sh
python3 -m unittest tests.test_camp_guard
python3 -m tools.camp_guard
python3 -m tools.camp_guard --recheck work/camp-guard
```

A fresh run creates a new directory under `work` and prints its path. Use that directory for later rechecks. The gallery links local screenshots. No distributable file or previous preview is replaced.

For a combined image, use `camp_guard.build(commands)`, then apply other changes and call `camp_guard.run_variant(root, commands, trial)` or `camp_guard.verify(root, commands, trial)`. Use `camp_guard.cursor_map(trial)` when comparing core states. It maps the live lookup and original boundaries outside the edited span. The mixed speech is recorded separately under `events["853"]["live"]`. In Mesen the lower reply now starts at 14,040 and the default-name atlas starts are 11, 15 and 23. Earlier static fixtures retain their own timings and tile numbers.
