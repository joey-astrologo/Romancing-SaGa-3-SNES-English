# Character creation titles and defenses

The confirmation profile now shows the protagonist’s title, Sex, M or F, Phys DEF and Mag DEF in the project’s Bold font. The [existing name](creation-profile.md), [confirmation question](creation-labels.md), numeric values and weapon icons keep their positions. Tech, Spell, the seven attribute headings, the initial roster and the earlier setup choices still use Japanese here.

| Characters | Title |
| --- | --- |
| Julian, Thomas, Sarah, Ellen | Sinon Settler |
| Khalid | Royal Nomad |
| Mikhail | Marquis |
| Monika | Marquis's Sister |
| Katarina | Loanne Noble |

These are the same five remaster records as the corresponding [party titles](status-panel.md). The game selects the title and sex from the actor’s record. Changes to a player’s name leave both fields intact.

## Drawing the labels

The [builder](../tools/creation_stats.py) changes the call at `C5:971B` in character creation only. The five-byte stub at `C5:2AF8` calls [the new routine](../asm/creation_stats.asm) at `E3:FA37`. It reuses the [party redraw](../tools/direct_panel.py) for the title, sex value, numbers and icons. The shared status code and stored character data stay intact.

The first transfer uses VRAM words `1000–113F` for the title and sex value. The routine expands the first eleven graphics from `FD:7290` into 704 bytes of two-plane data. The layout at `E3:FB00` places four cells for each defense and three for Sex in VRAM words `1140–129F`. The question and Yes/No start at `12C0`, leaving just one spare cell. The field menu’s full label set would overwrite the confirmation. The lower labels need another graphics allocation or a different layout.

## Timing and tests

The timing loop uses a count per protagonist at `E3:FB30`, indexed by actor ID. The unadjusted version changed the seed for later encounters in the Snes9x timing probes. On the eight tested default Mesen routes, the prompt reader starts 3,372–3,408 master clocks later within frame 727. The difference after the wait is at most 20 master clocks. The game samples the same horizontal counter value and enters each intro event at the original clock. The timing checks cover these controller schedules and emulator versions. Physical hardware and other input timings remain unverified.

Run `python3 -B -m unittest discover -s tests -p test_creation_stats.py` for the local call, map bounds, timing data and dependency checks. Run `python3 -B -m tools.creation_stats` with the local sources, WLA-DX, Mesen and Snes9x for an isolated replay on Harbor. That cartridge has SHA-256 `dff0505995c9a386bff7e244c6b888e29f28887ec74ec751697aa39868bb1947`.

- Paired Mesen runs check all eight default heroes, No on Katarina’s profile and an eight-W name on Sarah. They check every letter, the player samples, confirmation transfer, event trace and unaffected pixels. The portrait can be in the other walking pose on the No and custom screens. The checker requires the entire portrait to match a recorded control pose. The [return to the roster](../tests/mesen/creation_stats.lua) is checked at ten sample frames as well as the settled screenshot.
- Snes9x checks each selected actor and its seed at frame 850. The standalone replay also checks Julian’s tavern screenshot, Khalid’s forest exit at frame 9559 and the controller-entered ABC encounter through frame 10600. The integrated build runs the ABC battle through its existing player-name checks.
- A combined image uses `replay(root, base, image)` and `verify(root, base, image)` with a control that restores the creation call, stub and three data or code regions. The paired check covers 13 screens, ten additional roster samples and eight pairs of seed readings.
