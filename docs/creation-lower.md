# Lower confirmation labels

The character confirmation now shows **Tech**, **Spell**, **Strength**, **Dex**, **Agility**, **Stamina**, **Magic**, **Will** and **Charm** below the two defenses. The numbers, icons, player name, title and choices keep their original positions. The labels use the same Bold shapes as the field [party status panel](status-panel.md). The earlier character selection, keyboard defaults and setup options still need translation.

## Video memory

The [Summit profile](creation-stats.md) filled the graphics space directly before the question and its choices. A second graphics transfer is available at `C5:F4A8`. The [new routine](../asm/creation_lower.asm) expands the lower labels into `7E:372C–3CAB` and queues that transfer. It writes only the previously blank VRAM words `1C00–1EBF`, leaving room before the name at `1EF0`. The [builder](../tools/creation_lower.py) checks the full 114-byte Summit routine before replacing its three references. The shared menu and field status readers stay intact.

Nine rows of three cells take 27 positions on screen. Six are identical blank cells. The map reuses one blank so the graphics occupy 22 cells or 704 bytes of ROM. The menu transfer writes 1,408 bytes including the second bitplane. Code uses `E3:FB40–FB64`, the map starts at `E3:FC00`, the timing table at `E3:FC80` and the graphics at `E3:FD00`.

## Timing and checks

In a separate Mesen probe on the combined Ridge build, all ten runs completed the second graphics transfer by scanline 239 at `C5:F4E2`. The tilemap writer returned on scanline 258 at `C5:F4F4`. The interrupt reached its final register restores at `C5:F507` on scanline 260. The transfer fits in the observed vertical blanking interval with little margin for extra work.

The additional transfer delays the prompt reader by 28,588–28,632 master clocks within frame 727 on the tested default routes. The difference after the next wait is at most 20 master clocks. The opening events and horizontal-counter samples match the control on all eight default routes. The Snes9x timing table uses five iterations for the first six actor IDs, eight for Monika and seven for Katarina. Different inputs, emulator revisions and physical hardware remain unverified.

Run `python3 -B -m unittest discover -s tests -p test_creation_lower.py` for offline checks or `python3 -B -m tools.creation_lower` for the isolated build on Summit with the local sources, Mesen and Snes9x. The isolated cartridge SHA-256 is `998a37554837ec30ff52ae73b0fbd438974de71324510ecc5923801e20674eb5`.

- The [Mesen script](../tests/mesen/creation_lower.lua) captures an 8 KiB VRAM region on all eight heroes, a No response as Katarina and a custom eight-W name as Sarah. The verifier checks both planes of every cell against the Bold reference, the empty region on the control and every neighboring byte. It checks the final pixels, player records, confirmation transfer and intro events.
- The 13 screen comparisons include the custom name in dialogue. Walking portraits on the extra No and keyboard screens, Khalid’s steps at frames 816 and 840 and the advance arrow may differ in phase. Each accepted pose must match a recorded control frame exactly. The checker also compares ten frames of the return to the roster.
- Snes9x checks the chosen actor and startup seed on each default route. The standalone run also checks the ride route’s tavern screenshot, Khalid’s forest exit and Julian’s first encounter after entering ABC. Combined runs use `replay(root, base, image)` and `verify(root, base, image)` with an otherwise identical control.
