# The war camp greeting

[Compare the greeting screenshots](../work/camp-advance-review.html) · [Builder and verifier](../tools/camp_advance.py) · [Renderer](../asm/camp_advance.asm) · [Tests](../tests/test_camp_advance.py)

This trial translates line 60854, the opening question in event `852`. The game looks up the name on the first row. The second row reads “why in the world are you here?” and occupies 163 of the available 224 pixels. Both rows use Bold with the default name. The [standalone results](../work/camp-advance/greeting.json) compare Atlas `1a56d0ae` against `c08f8482`.

## Dynamic name and punctuation

The original `4A 06` instruction expands the name into work RAM. The new renderer checks the event, script bank, return address, end address, buffer length, spelling and glyph position. The default three bytes produce three Bold blocks spelling “Monika,”. Other names keep their native glyphs.

The return address for the default name points to `4E 01 E8` at `ED:64E2`. The first two bytes tell the game to skip the original Japanese comma. An edited name advances the saved return address by two bytes during the first glyph. That selects the native comma at `ED:64E4` and prevents a second adjustment. Both paths spend exactly one frame on punctuation. Thirteen non-drawing instructions after the eleven English blocks preserve the original pause. Other ED names pass through to the [earlier renderer](camp-continued.md).

## Controller routes

Four Snes9x comparisons run from power-on with identical inputs on both images and blank FF save data. Julian’s second schedule changes a later input. The verifier maps all 29 moved instruction addresses and compares the event, scene, coordinates, cursor, limit and active flag across 71,020 paired samples. All 63 earlier screenshot pairs match byte for byte. The four new pairs differ only inside the upper dialogue window. Its foreground pixels match the expected masks.

| Hero | Both pause | Both advance |
| --- | ---: | ---: |
| Mikhail | 6,094 | 6,121 |
| Julian, both schedules | 25,427 | 25,441 |
| Khalid | 23,177 | 23,191 |

## Assisted name checks

The [room fixture](../tests/mesen/camp_continued.lua) redirects interaction 406 to event 852 in Katarina’s room. Its optional name override operates only while the game expands the actor command. The fixture restores the original actor and name before drawing. These are targeted RAM substitutions. They do not exercise the name entry screen.

| Name bytes | Renderer and punctuation | Both pause | Both advance | Paired records |
| --- | --- | ---: | ---: | ---: |
| A4 97 87 | Bold, comma in the third block | 7,895 | 8,032 | 1,029 |
| A4 97 88 | Native, same length with one changed glyph | 7,895 | 8,032 | 1,029 |
| A4 97 87 A6 A9 82 AE 8C | Native, full length sharing the default prefix | 7,900 | 8,032 | 1,039 |

Checks cover the buffer, renderer calls, saved returns, punctuation, eleven new draws, tile maps and foreground pixels. Edited names are compared directly to their Atlas counterparts. For each pair, the 34 subsequent tile captures and the later guard capture are identical. The verifier compares the remaining interpreter records and supply grants through frame 16,500.

## Storage and reproduction

The start of event 852 moves 66 bytes earlier to `ED:64DD`. The first wait remains at `ED:6540`, preserving the addresses of all later speech. The 115-byte routine begins at `E1:5850`. Its three masks occupy `E1:A940–A9FF`. A jump at `FA:5B00` selects the new routine. The builder checks the parent image, Steam text, native name, occupied ranges and patch round trip. It verifies seven FF script gaps totaling 4,165 bytes. The [read and execution watch](../tests/mesen/camp_advance_space.lua) recorded zero accesses on Atlas over 16,500 frames of the assisted camp replay. It covers the new code, name masks and script prefix, including their HiROM mirrors. These checks cannot prove the new ROM locations are unused on every possible route.

The trial has 105 translated passages across 52 scripts. CPU tests cover all 3,072 selectors, 24,576 primary positions and 4,096 extra positions. The image uses 1,200 primary and 64 extra markers. A separate test image exercises 1,784 patterned positions.

```sh
python3 -m unittest tests.test_camp_advance
python3 -m tools.camp_advance --watch
python3 -m tools.camp_advance
python3 -m tools.camp_advance --recheck work/camp-advance
```

Fresh runs print a private replay directory. Substitute that directory in the last command to recheck results and regenerate the gallery. For integration use `camp_advance.build(parent)`, `cursor_map(trial)`, `run_variant(root, parent, trial)` and `verify(root, parent, trial)`. The optional `controls` directory lets a combined replay reuse previously checked Atlas captures. The verifier checks the image hashes and writes `greeting.json`.

The [combined Relay replay](../work/relay1/camp/greeting.json) on `9db767a3` passed the same checks against Atlas. The 67 controller screenshots and all four controller traces also match the standalone trial byte for byte.
