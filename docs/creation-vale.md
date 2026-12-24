# Opening character roster

Vale shows the names and titles of all eight protagonists on both character-selection pages. The ages, portraits and cursor retain their original positions. The Japanese page headings, sex choices, age suffix and instructions still need translation. The default keyboard contents and saved names are unchanged.

| Men | Title | Women | Title |
| --- | --- | --- | --- |
| Julian | Sinon Settler | Sarah | Sinon Settler |
| Thomas | Sinon Settler | Ellen | Sinon Settler |
| Mikhail | Marquis | Monika | Marquis's Sister |
| Khalid | Royal Nomad | Katarina | Loanne Noble |

## Drawing the roster

The [builder](../tools/creation_vale.py) checks the original selection records at `FE:961B` and the native name and title sources. It changes two local calls at `C5:9CAD` and `C5:9CD4`. The [renderer](../asm/creation_vale.asm) uses the same English names as the [party list](party-names.md) and reuses five title graphics from the [status panel](status-panel.md). The name source uses four 16-pixel cells per protagonist. Katarina is widest at 44 pixels. The full Marquis's Sister uses 85 pixels within the 112-pixel title area.

Each draw prepares two 512-byte rows for the existing menu transfer. Unused columns are cleared so a shorter label can replace a longer one. Code occupies `FF:FA03–FA8E`, timing counts use `FF:FB00–FB03` and graphics use `FF:FC00–FFFF`. The timing loop runs 12 iterations per entry on the first page and seven on the second. Earlier trials changed the startup seed on Snes9x. These counts preserve the observed seeds on both pages. Other inputs, emulator versions and physical hardware remain unverified.

## Repeat the checks

Run `python3 -B -m unittest discover -s tests -p test_creation_vale.py` for offline checks. Run `python3 -B -m tools.creation_vale` with the local sources, WLA-DX, Mesen and Snes9x for a separate trial on Ridge. Its SHA-256 is `9ed89144d4489c6fe50e4f1e4409cc792773b6fec545a567c23e2da909556271`.

- The [Mesen controller replay](../tests/mesen/creation_vale.lua) checks 68 complete 1,024-byte transfers, both selection pages, all eight confirmation profiles and their event clocks. It repeats the opening with an eight-W player name and follows Katarina’s No choice back to the initial roster. The verifier compares each letter against Bold and every surrounding pixel against the paired control.
- On the return path, Katarina’s portrait and Khalid’s step may be in a different animation phase. The verification requires a recorded control pose for these rectangles. The same check covers the small advance arrow in the custom-name dialogue. The confirmation text and the rest of the dialogue must match at the same frame.
- Snes9x checks each selected actor and startup seed. The standalone run also compares Julian’s tavern screenshot, Khalid’s exit and Julian’s first battle after entering ABC. A combined build uses `replay(root, base, image)` and `verify(root, base, image)` with an otherwise identical cartridge that restores the two original calls and clears the new data.
