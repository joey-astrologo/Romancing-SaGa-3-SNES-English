# Party status panel

[Atlas gallery](../work/atlas-preview.html#party) · [Builder and checker](../tools/status_panel.py) · [Graphics staging](../asm/status_panel.asm) · [Mesen route](../tests/mesen/status_panel.lua)

Choose Equipment in the field menu to see the panel next to the party. It shows a character title, Sex, Phys DEF, Mag DEF, Tech, Spell, Strength, Dex, Agility, Stamina, Magic, Will and Charm. The labels use the project’s Bold glyphs in the existing high-resolution menu. The numbers, weapon icons and HP, LP and level labels are native. The Japanese startup profile remains unchanged.

All 28 title slots match the Japanese remaster source. They supply 27 distinct English names because slots 14 and 23 both say Vagabond. Slot 6 keeps the remaster’s question marks. The title uses eight 16-pixel cells. The adjacent sex value has two cells. Bits 7 and 6 of the actor’s fourth byte encode M, F or an unspecified value shown as a question mark.

## Rendering and limits

Only the two field-menu calls at `C5:3C06` and `C5:3C76` enter the wrapper at `C5:2E45`. The wrapper saves the party index, runs the original `C5:D209` and waits for its uploads. It then stages 48 cells in `7E:2B28` and uses the existing map writer and DMA queue for 3,072 bytes at VRAM word `1000`. Out-of-range title IDs skip the extra upload. The earlier experiment with a conditional hook in the common routine affected startup timing on Khalid’s route. The field hooks leave that routine and its startup callers intact.

The packed labels and layout start at `FD:7290` and `FD:7750`. The expander and title directory start at `FD:9CB0` and `FD:9E00`. Title graphics start at `FD:9F30` and `FD:B830`. The builder checks the original field calls, reader signatures, title bytes and empty storage before writing.

The panel takes two extra frames to open, about 33 ms. A frame-by-frame check on a temporary two-member party showed a clean first opening. **Switching party members can briefly show Japanese text.** The new character’s title was Japanese for four frames, with the defense headings also in Japanese for the last two frames. The English panel then displayed Masked Crusader and M correctly. This separate probe copied Katarina’s record into the second slot and changed the actor, title and sex. The automated title sweep below covers settled frames only. Removing the flash will require suppressing or replacing the intermediate uploads during a switch.

The [six-member replay](../tools/party_switch.py) opens Equipment after Julian’s first forest battle and presses Down six times. The verification matches the title, sex and all twelve labels for each character and Julian again. It checks the return to the field menu and records the first 17 frames for each selection. In the initial Atlas run the six changes showed the original title for 6, 6, 3, 3, 2 and 5 captured frames respectively. These counts can vary with capture timing. The test rejects partial titles and any label that fails to settle in English.

## Repeat the checks

Run `python3 -B -m unittest discover -s tests -p test_status_panel.py` for the call sites, title pointers, graphic data, layout and rejection tests. Run `python3 -B -m tools.atlas_preview` for the integrated replay. To repeat just the panel with the same inputs and local Mesen installation, run this from the project root.

```sh
python3 -B - <<'PY'
from pathlib import Path
import tempfile
from tools import atlas_build, field_build, regression, status_panel

parent = field_build.build()
trial = atlas_build.build(parent)
control = atlas_build.control(parent, trial, status_panel)
root = Path(tempfile.mkdtemp(dir=regression.WORK, prefix="status-panel-"))
status_panel.replay(root, control, trial[1])
print(root, status_panel.verify(root, control, trial[1]))
PY
```

The paired run starts with blank SRAM, follows Katarina to Loanne Palace, opens the panel, returns with B, opens the panel again and enters equipment with A. It compares six screens, both original staging buffers on each draw, the complete English upload and all pixels outside the translated rectangles. The 128-byte actor record and 128 bytes starting at `7E:F300` must match except for the measured two ticks of play time per opening. The title sweep loads the trial’s own room checkpoint 28 times. It changes only the first actor’s title and sex bits, cycles through M, F and the unspecified value, and checks both the staging bytes and every rendered letter.
