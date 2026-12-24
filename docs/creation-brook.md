# Opening roster choices

Brook finishes the labels on the two [Vale character rosters](creation-vale.md). Both banners and the options use **Male** and **Female**. The right page shows **Gender**, then the selected option after pressing A. The bottom instruction changes from **Select a gender.** to **Select a character.** Ages retain the original digits with **yr** in the former 歳 cell.

The local remaster strings supply *Select a character.* (system 80), *Gender*, *Male* and *Female* (system 150–152 and 420–422). The first instruction mirrors the wording of system 80. The age abbreviation fits in one 16-pixel cell. The shorter page banners reuse the options. The new graphics use the existing Bold font. The name editor, saved names and original player records are unchanged.

## Tile layout

The [builder](../tools/creation_brook.py) redirects only the opening selector's calls at `C5:8831`, `C5:88BB` and `C5:89A3`. The [renderer](../asm/creation_brook.asm) expands a one-bit mask into the menu's two-bit format at `$2B28`. Existing transfers upload 17 cells starting at VRAM word `$2D30` and refresh the last ten at `$2E10`. Each 16-pixel cell spans four tile numbers.

| First tile | Cells | Use |
| --- | ---: | --- |
| `01A6` | 3 | Male |
| `01B2` | 3 | Female |
| `01BE` | 3 | Gender |
| `01CA` | 1 | yr |
| `01CE` | 7 | Instruction |

The second upload repeats the last two cells of Gender and the age suffix before replacing the instruction. The longer instruction occupies 100 of its 112 pixels. The code occupies `FF:F380–F3D6`, the timing table `FF:F3FC–F3FF` and the 27 source cells `FF:F400–F75F`. The renderer waits eight loop iterations on the first page and 16 on the second when accepting a gender. Tests established these values from the startup seeds on the recorded Snes9x inputs. Other controller timings, physical hardware and other emulator versions remain unverified.

## Checks

Run `python3 -B -m unittest discover -s tests -p test_creation_brook.py` to check the hooks, source guards, storage, checksum and each map reference. The tests decode the actual tile at each reference and compare every glyph pixel against Bold. This catches a wrong age index even when the source graphics are correct.

Run `python3 -B -m tools.creation_brook` with the local sources, WLA-DX, Mesen and Snes9x to build and compare an isolated trial on Vale. Its SHA-256 is `0cf7c8ff1762174b75584208071546db1f3dbd06fdc9ff40b54272739c1b5de8`. The combined preview passes an otherwise identical control and the trial cartridge to `replay(root,base,image)` and `verify(root,base,image)`.

- The [replay](../tests/mesen/creation_brook.lua) samples the opening, the highlighted gender and the accepted choice for eight heroes, a No response and a custom eight-W name. The return from No brings the total to 31 paired roster screenshots. See `trial/Julian/opening.png`, `trial/Katarina/choice.png` and `trial/Katarina/selection.png` in the capture directory.
- Checks cover the ink and cleared cells, original cursor, ages, 68 name and title buffers, confirmation records, event timing and custom-name dialogue. On the men's choice and return screens, Khalid can be at a different step. His portrait must match a recorded pose in the control's return animation.
- The paired Snes9x runs check all eight startup actors and seeds. The standalone run also checks Julian's tavern frame, Khalid's forest exit and the first battle with the name ABC.
