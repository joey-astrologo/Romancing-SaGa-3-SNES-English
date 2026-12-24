# Character creation confirmation

The final confirmation asks **Are you sure?** Use the default **Yes** to start the story or press Right and choose **No** to return to the initial character selection. The profile statistics, Japanese default names, roster and other setup prompts remain as they were.

## Source and layout

The [builder](../tools/creation_labels.py) decodes the 17 one-byte glyphs at `FD:FBCF` with the local SFC table and checks each phrase against the remaster’s system text. The system IDs identify matching text. The repeated Yes and No entries do not establish which remaster screen calls them.

| SFC cells | Original | Remaster | System ID |
| --- | --- | --- | --- |
| 0–8 | これでいいですか？ | Are you sure? | 808 |
| 9–11 | Three spaces | Kept native | |
| 12–13 | はい | Yes | 1252 |
| 14–16 | いいえ | No | 1253 |

The original menu requests list `2A` from `C5:DD03`. A single call at `C5:973D` now goes through a 14-byte entry at `C5:2A12` to the existing fixed-cell reader at `C5:F96C`. The source string, shared menu code, player names and status profile calls stay intact. The labels use nine distinct 16 × 16 Bold cells. Seven cells occupy `D6:AD20–ADFF`. The pointer table and two more occupy `D6:BF20–BF81`. This keeps the original 1,088-byte transfer to VRAM word `12C0`, including the spaces and the game’s blue highlight. The prompt uses 73 ink columns within 144 available.

## Timing

The English reader finishes sooner. In an early trial without compensation the Snes9x replay of Khalid’s opening missed the forest exit. The local entry now waits for 195 iterations before the reader. This preserves both tested Snes9x routes. Mesen measured up to 20 master clocks of difference on return from the first wait. Each tested default hero then had the same horizontal counter sample at `213C` and identical opening event clocks. Other input timings, emulator versions and physical hardware could still differ.

## Checks

Run `python3 -B -m unittest discover -s tests -p test_creation_labels.py` for pointer, layout, timing-loop, graphics and drift checks. Run `python3 -B -m tools.creation_labels` to build an isolated trial on Atlas and run both emulator checks in a new directory under `work/`. Its SHA-256 is `cd04049825cae3b885ca32afcbdfd8cb3d58bcd1d0947a0f025490de062a7921`.

- [Mesen](../tests/mesen/creation_labels.lua) starts with a pinned power state and blank SRAM on each cartridge. Eight controller routes retain the default name and choose Yes. The ninth picks No as Katarina. The checker compares 11 screen pairs, the complete English staging buffer, every Bold letter in its correct color and every pixel outside the label boxes. It also checks the selected actor, name bytes, player samples, frame timing, seed sample and intro events. The No path must return to the same roster as the control without entering the intro.
- Snes9x compares the tavern screenshot on the ride route byte for byte and checks Khalid’s forest exit at frame 9559 on each cartridge.
- A combined build can use `replay(root, base, image)` and `verify(root, base, image)` with an otherwise identical control for the Mesen runs. The integrated tests keep the existing custom player name and save routes.
