# English battle artwork trial

[Compare Japanese and English frames](../work/popup-english.html) · [Checklist of effects](battle-graphics.md) · [Original animation](popup-oam.md)

Run `python3 -m tools.popup_english` with the Japanese Rev 1 ROM and Mesen. Two independent power-on replays use private SRAM and temporary cartridges. The checker writes the gallery after both pass. Repeat the comparison offline with `python3 -m tools.popup_english --recheck work/popup-english-ROW`, using the directory printed by the run. Run the [focused tests](../tests/test_popup_english.py) with `python3 -m unittest discover -s tests -p 'test_popup*.py'`.

## Shared tile assignment

The [CPU observer](../tests/mesen/popup_assignment.lua) records the following chain 155 times per replay. The game reads a layout ID, uses it to index the table at `C1:C2EB`, writes the result to staging RAM and reads the layout terminator `FF`. Mesen reports PCs `C1:C27B`, `C1:C292`, `C1:C295` and `C1:C27B` at these callbacks. Hardware OAM shows that assignment on the next replay tick. Addresses and values below are hexadecimal. Slot numbers are decimal.

| Position | Layout | ID | Table | Tile | Slot | Staging RAM |
|---|---|---|---|---|---|---|
| Miss 1 | E8:CA2A | 1A | C1:C305 | 64 | 17 | 7E:CC46 |
| Miss 2 | E8:CA2E | 1B | C1:C306 | 66 | 18 | 7E:CC4A |
| Stun 1 | E8:CA2E | 1B | C1:C306 | 66 | 17 | 7E:CC46 |
| Stun 2 | E8:CA32 | 1C | C1:C307 | 68 | 18 | 7E:CC4A |
| Stun 3 | E8:CA36 | 1D | C1:C308 | 6A | 19 | 7E:CC4E |

The second Miss sprite and first Stun sprite share the same layout byte. An additional unrelated write at tick 12800 reuses slot 18 with tile `0C`. The checker includes that write separately.

## Temporary design

The [trial](../tools/popup_english.py) keeps the layout and CPU code intact. It draws **MIS** across both upper tiles of object `64`, including its previously transparent left half. Object `66` supplies the shared **S**. Objects `68` and `6A` finish the second word with **TU** and **N**. The white strokes, gray lower edges and black drop shadows use the existing palette. These are small hand-drawn battle sprites. The Bold text renderer is unchanged.

A count following a zero represents a run of transparent plane bytes within a 24-byte tile. Encoding the eight tiles `64` through `6B` separately fits the existing 104-byte span at file offsets `22F9BE–22FA25`. Only that span and the four checksum bytes can change. The [Japanese literal-record offsets](battle-graphics.md) apply to the source image. They move within the trial span because the new tiles compress to different lengths.

## Results and limits

- Across 202 paired captures all 544 OAM bytes and 512 palette bytes agree per frame. In the observed 4 KiB video region, only tiles `64,65,67,69,6B` change. They differ on ticks 11048–11082 and 12726–12760, totaling 70 snapshots. The other 132 snapshots match exactly. This protects the ten digits, neighboring glyphs and observed status graphics.
- Hardware timing remains 31 frames per effect. The checker composes the visible pixels in slot order, including overlap while the pieces bounce, and checks them against rendered screenshots. It accounts for the same one-to-three-frame screenshot delay measured in Japanese.
- Miss extends left into its first object's old blank area. All foreground pixels stay on screen at this right-side party position. The two pieces can overlap early in the bounce. The shadow from MIS ends before the shared S. A repeat English replay verified the removal of two stray black pixels without changing any letter strokes. Check legibility on brighter backgrounds, other target positions and other uses of these tiles before adopting the design.
- This trial covers the opening fight only. It does not establish the safety of replacing these graphics throughout the game. The playable build is unchanged.
