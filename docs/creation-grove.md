# Choosing a star and signature weapon

After name entry, Grove presents both setup pages in English. The right page shows the name, gender, title and selected star. The left page shows the character's title, age and choices. The original age digits, hand cursor, highlights, defaults and stat calculations stay in place.

| Star | Short description |
| --- | --- |
| Artemis | Hunters |
| Athena | Scholars |
| Zeus | Monarch |
| Ares | Warriors |
| Hermes | Traders |

The names and descriptions come from remaster system entries 121–130. The descriptions use the noun from each sentence to fit the available three cells. The two instructions use entries 120 and 135 verbatim, **Select star of destiny.** and **Select signature weapon.**

The original SFC order is Sword, Greatsword, Axe, Club, Shortsword, Spear, Bow, Martial Skill and None. Remaster entries 137–145 reverse the order of Spear and Shortsword. The English labels follow the original SFC choices, preserving the connection between each highlighted weapon and its stat changes.

## Names and graphics

The [builder](../tools/creation_grove.py) reuses the [Vale roster](creation-vale.md) name graphics and the [party title](status-panel.md) lookup. The [renderer](../asm/creation_grove.asm) compares all eight player-name bytes with the original actor record before displaying a default name in English. The keyboard still opens with the Japanese default. The stored name and keyboard editing logic stay intact.

Custom names use the existing eight fixed-width cells in this high-resolution view. Eight consecutive capital W letters fit within 128 pixels, but the horizontally doubled glyphs look blocky and sit close together. Each of these cells is checked against the existing Bold glyph at double scale. Dialogue uses the existing proportional renderer.

The setup changes use only local calls and map data in bank C5. The title transfer uses eight cells for the title plus four for the default name. Star names occupy three cells with a one-cell gap before the description. The selection highlight covers all three name cells. Martial Skill, the widest weapon, uses 62 of 64 pixels. The first prompt transfer writes 22 cells. Only the first ten change on the second prompt. The remaining twelve hold the character labels.

| ROM location | Contents |
| --- | --- |
| `E6:E182–E368` | Rendering and name comparison |
| `E6:E3E0–E3E9`, `E6:E3F0–E3F8` | Star offsets and nine timing counts |
| `E6:E888–ED07` | Nine four-cell weapon graphics |
| `F9:99E8–9E47` | Five seven-cell star rows |
| `FD:DBA0–DF9F` | Prompts and character labels |

## Replay and limits

Run `python3 -B -m unittest discover -s tests -p test_creation_grove.py` for offline checks. With local sources, WLA-DX, Mesen and Snes9x available, `python3 -B -m tools.creation_grove` runs a paired trial on Brook. The isolated trial SHA-256 is `4612467c7f2707354b90cbf4868c5e4f00994495249c775f92073300f7e8b22f`. A combined preview calls `replay(root,base,image)` and `verify(root,base,image)` with a matching control that restores just this component.

- The [default and custom routes](../tests/mesen/creation_grove.lua) cover 20 setup screens across all eight protagonists, declining Katarina's confirmation and entering eight W letters for Sarah. They compare black and blue ink, nontext pixels, character records, confirmation, intro clocks and custom-name dialogue.
- The [controller loop](../tests/mesen/creation_grove_cycle.lua) checks 21 additional setup screens. Julian cycles through every star and weapon, wraps both lists, returns to the stars with B, moves up from Sword to None and Martial Skill, then confirms. The final profile and recorded IDs must match the control. See `trial/cycle/stars1.png`, `trial/cycle/weapons7.png` and `trial/cycle/profile.png`.
- The portrait can be in another walking pose on the same frame. Each 54 × 74 pixel crop on both cartridges must match one of the three [control hashes](../tests/mesen/creation_grove_poses.json) for that specific actor. The declined confirmation checks Katarina’s pose the same way. Back on the roster, only Khalid’s 40 × 62 pixel walking sprite can vary, and it must match one of the three original Brook frames at ticks 812–848. Every pixel outside the relevant portrait must match. To reproduce the setup poses, pass an empty directory and the control image to `check_poses(root,base)`. It records frames 645–690 every three frames.
- The weapon renderer uses eight actor-specific delay counts and one for English custom names because the later field seed depends on the horizontal counter. Snes9x checks every default actor and seed at frame 850. The standalone run also checks Julian's tavern, Khalid's forest exit and Julian's first battle after entering ABC. Different controller timings, other emulator versions and physical hardware remain unverified.
