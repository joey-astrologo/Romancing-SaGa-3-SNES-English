# Battle popup hardware trace

[Step through the captured frames](../work/popup-oam.html) · [Earlier screen-only audit](popup-audit.md) · [ROM and VRAM addresses](battle-graphics.md)

Run `python3 -m tools.popup_oam` with the normal Japanese Rev 1 ROM and Mesen setup. The [checker](../tools/popup_oam.py) runs the opening battle from the existing power-on fixture in a temporary home with private SRAM. The [observer](../tests/mesen/popup_oam.lua) records a screenshot, 544 bytes of object attribute memory (OAM), 512 bytes of palette RAM and the 4 KiB video RAM region starting at byte offset `8000` on every frame of two intervals. Use `python3 -m tools.popup_oam --recheck work/popup-oam-ROW` with the printed run directory to repeat the checks offline. The [unit tests](../tests/test_popup_oam.py) cover high table bits, overlaps, palette changes, adjacent tile corruption and interval boundaries.

## Hardware observations

Frames use the shared opening replay clock. The first capture interval is 11016–11120 and the second is 12704–12800. Two independent replays agreed byte for byte across all 202 OAM, palette and video RAM snapshots.

| Effect | OAM frames, inclusive | Slots, decimal | Top-left tile IDs, hex | Visible tile IDs, hex | Final glyph origins |
|---|---|---|---|---|---|
| Stun | 11051–11081 | 17, 18, 19 | 66, 68, 6A | 67, 69, 6B | (160,144), (168,144), (176,144) |
| Miss | 12729–12759 | 17, 18 | 64, 66 | 65, 67 | (228,160), (236,160) |

Both effects occupy OAM for 31 frames. Size mode 3 with the small size bit selects 16 × 16 objects. The upper right 8 × 8 tile carries the glyph. The other three quadrants are transparent in every active snapshot. Add eight pixels to the OAM X coordinate for the glyph origin. Attribute `3A` selects palette 5, priority 3, the first name table and no flipping. Priority rotation is off. Earlier slots cover later ones where their opaque pixels overlap. The checker reconstructs the output from the ROM glyphs and verifies every exposed pixel against a matching screen.

At the start of Stun all three objects have X 146. The second and third also have the same Y coordinate. Their horizontal positions separate in two-pixel increments as each object bounces. Stun reaches its final uninterrupted row on frame 11066 and Miss on frame 12740. Screen captures can repeat a pose and trail OAM by one to three frames. The gallery reports both clocks and selects the most recent compatible pose for each image. The rendered image count can therefore vary between runs.

## English design implications

The upper-right tile `67` of object `66` is shared between two different character positions. Replacing just that glyph changes both labels. Independently lettering the words requires either a design that shares that piece or a separate tile assignment for one effect. Filling the transparent quadrants also creates overlap where the objects are only eight pixels apart. The next step is to trace the code that assigns the objects and check for an unused tile across the full range of battle effects. This trace covers one Japanese encounter. It does not establish free space or change any graphics in the pilot.
