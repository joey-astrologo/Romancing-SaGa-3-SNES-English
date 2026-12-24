# Default names on the confirmation profile

The character confirmation screen now shows Julian, Thomas, Mikhail, Khalid, Sarah, Ellen, Monika and Katarina in English. It uses the same Bold shapes and eight fixed 16-pixel cells as the high-resolution name field in the party menu. A custom name stays as entered. The Japanese roster, initial keyboard contents, setup options and profile statistics remain separate work. The [confirmation prompt](creation-labels.md) retains the Relay reader.

## Display and timing

The [builder](../tools/creation_profile.py) checks the existing 67-byte reader against its Relay digest. The call at `C5:95D4` still enters `C5:2950`. The [updated reader](../asm/creation_profile.asm) reads the first name byte in WRAM. For an English custom name it goes straight to `C5:2900` after five timing instructions. Other names take two timing reads of the direct-page pointer before using the six-byte lookup at `C5:2A2A`, which reads the lead actor ID and falls through to the existing [party reader](../asm/party_names.asm). That reader compares all eight bytes with the actor’s Japanese record at `FD:1480 + actor × 8`. Only an exact match selects the English table at `C5:29A0`. The original buffer stays intact. Slot labels at `C5:2970` continue to read the name from the individual save.

The game samples the horizontal counter at `C0:01AA` for the field random seed. One early version changed the default tavern and forest routes. Another matched all eight default seeds but changed the timing and enemy group of Julian’s first encounter after typing ABC. The separate custom path restores the original ABC encounter at the original input frames. The Snes9x test checks the full approach, transition, Khamsin and ABC command screenshots against the existing Field references. It verifies the ABC lettering independently. These checks cover the specified controllers and emulators. Other input timing and physical hardware remain unverified.

## Replay

Run `python3 -B -m unittest discover -s tests -p test_creation_profile.py` for offline checks. With local sources, WLA-DX, Mesen and Snes9x installed, `python3 -B -m tools.creation_profile` builds an isolated test on Relay and prints its temporary directory. The isolated cartridge SHA-256 is `223751d0d579729f3261ab854daefaec77a30d4229188cd2eba11edbf61adeed`.

- [Mesen](../tests/mesen/creation_labels.lua) starts every default route from pinned power and blank SRAM and selects Yes. A second Katarina run selects No. The checker compares all eight names against Bold, the two 128-byte player samples, confirmation graphics, all pixels outside the name rectangle and the full clock and event trace. The return to the roster must match pixel for pixel.
- A [custom-name replay](../tests/mesen/name_entry.lua) erases Sarah’s default name and enters eight W’s. It compares the confirmation screen at frame 1370, the following dialogue at 2330, the stored name and event trace. That name occupies all eight slots. Both screenshots must match the control in full at the same frames, including Sarah’s walking portrait and the dialogue advance arrow.
- Snes9x reads the selected actor and WRAM byte `7E:000A` at frame 850 after the startup counter sample. In selection order the default traces give `B0 B6 B3 B5 B0 B8 B1 B2` on both images. The standalone run also compares the ride route’s tavern screenshot and checks Khalid’s forest exit at frame 9559.

A combined build uses `replay(root, base, image)` and `verify(root, base, image)`. Its control restores the Relay reader and removes the actor lookup. The checks cover 13 screen pairs and eight pairs of Snes9x seed samples.
