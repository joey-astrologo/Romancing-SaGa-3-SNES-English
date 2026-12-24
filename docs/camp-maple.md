# Monika accepts the request

[Compare the windows](../work/camp-maple-review.html) · [Builder and verifier](../tools/camp_maple.py) · [Brother renderer](../asm/camp_maple.asm) · [Tests](../tests/test_camp_maple.py)

Line 60989 is Monika’s answer to Mikhail’s request that she go to Podorui. Her reply now appears in the lower window. His preceding question about Count Leonid remains in Japanese.

> If you feel it best,<br>
> Brother, I shall<br>
> go gladly.

Steam closes the sentence with “then that is what I shall do.” That version took 24 frames to draw and missed the recorded input. On Mikhail’s route it advanced 30 frames late. The revised ending preserves the opening of the Steam sentence and the willingness expressed by 喜んで in the Japanese line. The three rows occupy seven, six and four blocks respectively.

## Live lookup

Brother comes from the SFC character table’s slot FC. It is a fixed form of address for Mikhail. The game still reads the four Japanese bytes and advances by one, two and one bytes for the three glyphs. The [renderer](../asm/camp_maple.asm) checks the current event, end address, saved return, length, spelling and cursor before drawing the English blocks.

The first 48 pixels of the second row match the three masks used for [Monika’s warning](camp-brook.md). The builder verifies those 192 bytes against the newly composed row before reusing them. This saves ROM space and keeps the lettering continuous across the split.

Fourteen ordinary blocks, two line breaks and five dispatches for the name and return give a total of 21 frames on both cartridges. The Brother lookup occurs eight frames later on Maple because it opens the second row.

## Controller replays

The verifier compares 71,020 frame samples from four Snes9x pairs starting at power-on with blank FF save data. It accounts for the earlier script addresses moving by 48 bytes and models each instruction of both versions of the reply. All four routes reach the same six-frame pause and continue on the same frame.

| Route | Pause | Advance |
| --- | ---: | ---: |
| Mikhail | 6,865 | 6,871 |
| Julian, both schedules | 26,185 | 26,191 |
| Khalid | 23,935 | 23,941 |

One Julian schedule delays a later button press. Of 127 paired screenshots, 123 match byte for byte. In each of the four changed screenshots the verifier checks the Bold lettering and requires identical pixels outside the 144 × 48 lower text area.

## Assisted checks

The [Mesen fixture](../tests/mesen/camp_maple.lua) redirects an interaction in Katarina’s room into event 852. Two of three cases temporarily change Monika’s name during other lookups. They bypass name entry and leave the Brother slot unchanged.

Each pair reaches the pause at frame 11,167 and resumes at 11,322. The verifier checks the full tile map, patterns and visible letters on page 16 at frame 11,179. The 34 other page snapshots and the guard snapshot must match. The earlier name lookups, live place names, two-frame escort scroll, inventory grants and nested event return are also checked.

## Storage and reproduction

Event 852 now occupies ED:609B through ED:6A91. The new renderer uses 119 bytes from ED:9B80. The [storage watch](../tests/mesen/camp_maple_space.lua) checks the 48-byte extension and ED:9B80–9BFF, including HiROM mirrors, during the default Cedar replay. This covers that route only. The compatibility checks apply the same 48-byte shift to the earlier camp instructions, preserving the existing WRAM addresses, input frames and scroll checks.

The 52 scripts contain 114 translated passages with 1,541 markers. The probes check all markers and 3,072 selector lookups. The seven tracked gaps total 3,075 bytes. Only 155 bytes remain immediately before event 852 within its current marker region.

Use the project’s local inputs, assembler and emulators from the project root.

```sh
python3 -B -m unittest discover -s tests -p test_camp_maple.py
python3 -B -m tools.camp_maple
```

To recheck the saved standalone comparisons, run `python3 -B -m tools.camp_maple --recheck work/camp-maple`. The dialogue-only trial SHA-256 is `519ab611247b409f856424c5fb895bec53eaa60657d2321a2192fcf98604232c`. The integrated checks use the same verifier with Cedar as the parent.
