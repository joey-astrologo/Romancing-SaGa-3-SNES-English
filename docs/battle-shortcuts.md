# Defend, Flee and canceled battle commands

[Before and after](../work/catalpa-battle/final/index.html) · [Detailed checks](../work/catalpa-battle/final/results.json) · [Builder](../tools/battle_shortcuts.py) · [Renderer](../asm/battle_shortcuts.asm)

## What remained in the opening

The [battle graphics inventory](battle-graphics.md) and [forest graphics study](combat-art.md) identify Miss, Stun and Blind as the confirmed text-bearing popup sprites. The 16 observed status and cursor sprite starts have identified uses. The tested Feint evasions sidestep, and the tested forms of confusion show stars. Those cases supply no separate word to redraw. The wider checklist still includes initiative, defeat and additional battle feedback.

The [42-spell regression](magnolia_slots_matrix.md) exercises the ordinary list and action paths. Shoulder buttons use other paths. During Julian’s first forest fight, **L** displayed 防御 and **R** displayed 退却. Pressing **B** to cancel also replaced the highlighted English command with its original Japanese name. Both shortcuts can be used from the second, third and fourth rows.

The English names match the supplied Steam archive in two independent categories. The SFC addresses come from FD:9800 plus twice the entry index, with the resulting offset relative to FD:9A00.

| Button | SFC entry | Source | Japanese | Steam system / skills | English | Bold width |
| --- | --- | --- | --- | --- | --- | --- |
| L | 25 hex | FD:9B16 | 防御 | 242 / 258 | Defend | 38 |
| R | 00 hex | FD:9A00 | 退却 | 243 / 259 | Flee | 23 |

## The isolated trial

The builder checks the pointer entries, original bytes, archive strings and all three call sites. C2:3C48 and C2:3C79 share the shortcut routine. It replaces just the left rail and five interior tiles on each of two tile rows. C2:3D1A restores the original selected command through the existing weapon and skill renderers. Longsword uses its previous tile copy. Demilune enters the previous routine with its expected adjusted pointer.

The [first trial](../work/catalpa-battle/test/trial/spear/draw.tsv) changed the 60 Hz clock and random cursor from frame 10621 when Thomas defended on the six-cell spear menu. The draw then ran to scanline 224. The retained trial skips the first disposable Japanese character for the two shortcuts and Longsword. It draws the second character in its native position and restores the source, byte limit and character count. The tested timing loop keeps these calls near their original duration. The two versions now agree on the timer and cursor at every sampled frame. No combat calculation or input rule is patched.

The overlay occupies part of 5E:6800–6B7F and the three four-byte calls. The reserved 5E:6800–6FFF area matches the lower mirror on the centered parent and the Beech center image. The isolated parent is `0536c02479e6b7963f48f6f4a0c1d969d21df6b23f41dea6d0c4c029d575db22`. The trial is `edea8c38bcf82ea50ba1006414d4894b927cdf61a4e8ab039d50094c27cf0d0a`.

## Controller evidence

The ten Mesen pairs compare 49 shortcut and cancel draws, 222 CPU observations, 9,460 sampled frames of combat and party data including the random cursor, and 784 video samples. All compared instruction frames and return registers match. The largest measured CPU timing difference is 26,470 master clocks during a cancel redraw. Of 1,568 observed brightness writes per cartridge, 446 moved horizontally by up to 32 clocks. Their values, frames, scanlines and prior blanking state match. The video checks compare all 20 KiB sampled VRAM, sprites, palette and layer settings, including the two distinct transfer frames for the second row. A screenshot shows each result 34 frames after the draw.

* The party recording starts from power-on. Khalid, Julian, Ellen, Sarah and Thomas use shortcuts, then Thomas confirms Flee. The ordinary game returns to the forest and starts another encounter. The Skills case resumes this route at frame 11980.
* Other pairs start from the same ordinary frame 10400 checkpoint. They use the controller to navigate Thomas’s menu. Defend followed by A reaches the reward check at 11915 with both opponent HP values at zero. Flee followed by A returns to the field. No actor, command or encounter data is injected.
* B restores Khamsin, Longsword, Hand Axe, Hunting Bow, Long Spear, Quality Balm, Punch, Squall, Sweep, Parry, Artful Slash and Demilune. These checks exercise three- to six-cell panels. The existing narrow interword gap in Hunting Bow remains unchanged.

The two-cell Balm panel is narrower than the full Defend label and retains its old rendering. This trial also leaves rows beyond four and the escape-prohibited notice at C2:3CD9 outside the new path. Other loadouts, later positions and blocked escapes need their own recordings.

## Next untranslated panels

Confirming Defend changes the natural battle sequence. These three action panels appear in Japanese on both images. The pointers and both Steam languages agree. Wind Dart here belongs to a different table from Thomas’s spell announcement.

| Frame | Actor | Source | Steam category and zero-based slot | English | Current cells / Bold width |
| --- | --- | --- | --- | --- | --- |
| 10684 | Lobo | FD:3792 | enemy_skills 149 | [Conserve Strength](../work/catalpa-battle/final/trial/defend/91.png) | 6 / 100 |
| 10851 | Faye | FD:3864 | enemy_skills 170 | [Wind Dart](../work/catalpa-battle/final/trial/defend/92.png) | 7 / 53 |
| 11324 | Sarah | FD:2CDE | skills 131 | [Rapid Volley](../work/catalpa-battle/final/trial/defend/93.png) | 5 / 66 |

Conserve Strength needs more than the current 96-pixel interior. The other two names fit the current panels. The three screenshots in the gallery are source evidence for a later trial.

## Recheck privately

Run `python3 -B -m unittest tests.test_battle_shortcuts`. With the original local evidence available, `verify()` rechecks the saved pairs. To regenerate, run the following with a new folder.

```python
from tools import battle_shortcuts as s

folder = s.ROOT / "repeat"
s.replay(folder)
print(s.gallery(folder)["summary"])
```

For combined study pairs, call `record(folder / "control", base)` and `record(folder / "trial", joined)`. Pass their complete SHA-256 digests as `parent` and `candidate` to `gallery`. It checks that applying the same five edits to that control exactly reconstructs the candidate.
