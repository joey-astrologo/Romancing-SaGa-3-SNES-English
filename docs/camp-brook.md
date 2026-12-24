# Monika brings news of the coup

[Compare the windows](../work/camp-brook-review.html) · [Builder and verifier](../tools/camp_brook.py) · [Name renderer](../asm/camp_brook.asm) · [Tests](../tests/test_camp_brook.py)

Brook translates all of line 60863 and the final question of 60876. Mikhail’s question stays visible when Monika [introduces her escort](camp-vale.md). The three rows above it remain in Japanese. The passage count increases by one, and the manifest tracks the additional clause separately.

| Speaker | Text | Width in pixels | Blocks |
| --- | --- | ---: | ---: |
| Monika | Brother, I come bearing grave news! | 192 | 12 |
| | Godwin is conspiring to overthrow | 180 | 12 |
| | you and seize the throne! | 134 | 9 |
| Mikhail | And these people are...? | 127 | 8 |

The SFC version shows the warning in a single wide window with one input stop. Steam adds a pause after “news!” The translation keeps the SFC input sequence and the full Steam wording.

## Three lookups

The original instructions still fetch all three character slots. Slot FC is “Brother,” a fixed form of address. Slot 30 is Godwin. Slot FD is his title, Baron, which the Steam line omits. The SFC game still looks up the title after Godwin, and those two draw calls continue the English sentence. Composing each whole line before splitting it into blocks keeps spacing consistent.

The first and third names contain two-byte Japanese glyphs. The [renderer](../asm/camp_brook.asm) checks event 852, bank, event end, saved return address, buffer limit, every byte of the spelling, and the cursor after each glyph. On a mismatch it uses the earlier renderer chain. Edited names in other scenes continue to use the original handling.

| Lookup | Buffer bytes | Cursor offsets after drawing | English blocks |
| --- | --- | --- | ---: |
| Brother | 55 21 29 ED | 1, 3, 4 | 3 |
| Godwin | CF D9 84 B0 AE | 1, 2, 3, 4, 5 | 5 |
| Baron | 21 16 21 66 | 2, 4 | 2 |

## Timing on the original map

Snes9x starts from power-on with FF save data. The second Julian schedule delays a later button press. Each comparison uses the same controller inputs against Vale. The warning takes 41 frames to draw, eight longer than the original 33. A brief tap in the extra eight frames might behave differently. All four schedules have 17 frames at the completed warning before it advances. The translated question takes the same eight frames as the original.

| Route | Vale warning pause | Brook warning pause | Advance on both | Question pause on both | Advance on both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mikhail | 6,156 | 6,164 | 6,181 | 6,250 | 6,271 |
| Julian, both schedules | 25,476 | 25,484 | 25,501 | 25,570 | 25,591 |
| Khalid | 23,226 | 23,234 | 23,251 | 23,320 | 23,341 |

The verifier compares 71,020 paired frame samples. It models each dispatch, including name-buffer calls and returns, and accounts for the two relocated script ranges. Of 107 screenshot pairs, 95 match byte for byte. In the other 12 it compares the new lettering with the Bold font and requires unchanged pixels outside the translated rows. This includes the question during the reply from Sinon.

## Assisted checks and storage

The [Mesen fixture](../tests/mesen/camp_brook.lua) redirects interaction 406 in Katarina’s room into the camp event. Two of the three cases temporarily change Monika’s name for earlier or later lookups. The checks include all three new lookups, the greeting, Sinon, the later warning and the nested request. Godwin’s return and the title lookup share a dispatch.

Page 2 reaches the input stop at frame 8,187 and resumes at 8,262. Page 5 pauses at 8,631 and resumes at 8,802. The verifier checks the tile map, patterns and visible ink of both translations and requires unchanged tile data for the three earlier rows on page 5. The remaining 33 page snapshots and the guard snapshot match across each pair.

Event 852 begins at ED:6266 and still ends at ED:6A92. The new renderer and masks occupy parts of ED:9E00–9FFF and ED:C580–C6FF. The [storage watch](../tests/mesen/camp_brook_space.lua) records no accesses to those areas or the 118-byte script extension on the default Vale replay. This covers that route only. Across the script pools, 3,534 bytes remain free, including 614 immediately before event 852. The selector and marker probes verify 3,072 lookups and all 1,423 markers.

## Reproduction

Use the local project inputs, assembler and emulators. The standalone script builds its trial on Vale and creates a fresh directory under `work`.

```sh
python3 -B -m unittest discover -s tests -p test_camp_brook.py
python3 -B -m tools.camp_brook
```

To verify the saved standalone captures, run `python3 -B -m tools.camp_brook --recheck work/camp-brook`. The dialogue-only trial SHA-256 is `804d8e06da81d679087a4dbdd8b6477e9291cc152214b15cd953f64f89245970`. The integrated build runs the same checks with the combined trial as its second cartridge.
