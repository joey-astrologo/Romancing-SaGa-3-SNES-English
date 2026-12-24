# Leaving camp with Julian

[See the three exchanges and five name examples](../work/camp-alder-review.html) · [Builder and verifier](../tools/camp_alder.py) · [Tests](../tests/test_camp_alder.py)

This continues [Julian’s question](camp-spruce.md) to the end of event 854. Monika reassures Julian by reminding him he has already brought her safely to camp. Julian echoes that thought before the party heads out.

| Steam line | SFC adaptation | Window |
| --- | --- | --- |
| 61327 | You got me here safely.<br>I trust you,<br>Julian. | Three rows, waits for input |
| 61343 | If we did it once,<br>we can do it again! | Two rows, waits for input |
| 61350 | Let's go! | Automatic close |

The first line condenses the remaster’s longer reassurance and keeps the SFC call to the player’s name. The first row occupies 126 of 144 pixels. A separate row leaves room for an eight-character edit. The last window retains the original blank row and two full-width spaces, placing the short exclamation 32 pixels in from the text edge.

## Controller play

Snes9x starts from power-on with controller input only. The six comparisons cover Mikhail, Khalid and four Julian input schedules. Each cartridge contributes 115,620 field samples. The verifier checks all seven tracked values at each state change, including the event and cursor, map and coordinates, script limit and active flag. It maps moved addresses back to their commands and requires exactly four extra draws before Julian’s name. The two control routes and the opening through Julian’s question match frame by frame.

The old held-A schedule can press too soon for the longer text. Each wait below shows the first observed pause cursor and the first sample of the next command. The last column shows when event B3E begins.

| Input | Spruce first | Alder first | Spruce second | Alder second | B3E Spruce / Alder |
| --- | --- | --- | --- | --- | --- |
| Standard holds | 27087–27091 | 27094–27121 | 27117–27121 | 27151–27181 | 27470 / 27532 |
| First hold four frames later | 27087–27095 | 27094–27121 | 27121–27151 | 27151–27181 | 27501 / 27532 |
| A at 27100 and 27144 | 27087–27101 | 27094–27101 | 27129–27145 | 27132–27145 | 27495 / 27495 |
| A at 27110 and 27155 | 27087–27111 | 27094–27111 | 27138–27156 | 27143–27156 | 27507 / 27507 |

The standard hold begins at 27090 and lasts four frames. A hold starting at 27094 also fails to advance Alder because its leading edge is too early. Alder accepts the next fresh press at 27120, then the one at 27180. The 854 return is 61 frames later on the standard schedule and 31 frames later on the delayed schedule. With standard inputs Alder spends one additional frame at the old coordinates on map 253, updating to 96,1008 at 27355. The verifier checks every sample after return with those specific shifts. Both single-press schedules match every sample after return without any shift.

Of 231 screenshot pairs, 217 are byte-identical. The fourteen during these exchanges include different animation phases and partially printed windows under the old schedules. For both single-press schedules the verifier compares all visible text pixels in the three complete windows against the expected Bold glyphs. The final Julian screens at frame 27800 match on all four routes.

### When does A register?

[The input probe](../tools/camp_alder_pulses.py) starts another controller-only Julian game for each cartridge. It checkpoints the core after frame 27070 and restores that same cartridge’s checkpoint for each test. The first wait starts at 27087 on Spruce and 27094 on Alder. For the second wait a fixed press at 27100 gives starts of 27129 and 27132 respectively.

Nine one-frame presses per window and cartridge give 36 probes. On both cartridges an isolated A press one frame before, on, or one or two frames after the first pause sample leaves the window open until the fallback press. Presses three, four, five, six and eight frames after that sample all advance on the following frame. The two windows show the same input rule in these cases. This covers the measured schedules and tracked game state. It does not establish identical timing for arbitrary inputs or identical background animation.

## Live names and room checks

[The guard](../asm/camp_alder.asm) keeps the aligned Monika lookup. The new path checks the 854 return cursor and script limit and matches the length and all four original bytes for Julian. It draws three Bold blocks including the period, then clears the last block. The existing Latin keyboard renderer adds a period for this caller and retains its earlier invitation comma. Edited native names keep their original glyphs without a period. The Japanese honorific is omitted.

[The assisted Mesen fixture](../tests/mesen/camp_alder.lua) redirects a room interaction to 852 and borrows Spruce’s temporary 853 flag change to select 854. It substitutes player 0 and the chosen name in WRAM only during the lookup, then restores both. This bypasses keyboard entry. Tests cover Julian, Luna, eight wide Latin letters, a three-byte native name and an eight-byte native name sharing Julian’s four-byte prefix. The gallery decodes the complete video memory tiles in a fixed palette because the room window extends offscreen.

All five pairs verify the renderer, name buffer, saved 852 cursor, inventory grants and command order. The first 30 page dumps match. Pages 31 and 32 are checked against the expected text patterns. The lookup moves from 14401 to 14405, with the first Alder wait at 14411, 14412 or 14416 depending on name length. All runs advance at 14562, reach the next wait at 14588, return from 854 at 14761 and resume at ED:6A83 one frame later.

## Storage and checks

The 300-byte event starts at EF:8800 and ends just before EF:892C. It uses 117 more bytes, leaving 1,236 bytes in this pool. The other 52 event copies stay fixed. The Julian lookup at EF:88AA returns to EF:88AC. The two waits are EF:88AF and EF:8905. The E3 code uses 57, 61 and 65 bytes at E3:75FF, E3:76A3 and E3:CD3C. The three 64-byte masks start at E3:78E3, E3:C212 and E3:C315. The existing dispatcher retains its 189-byte size.

Twenty-eight new markers bring the total to 1,654 across 121 passages. The CPU checks cover 1,540 main markers, 114 overflow markers and 3,072 directory lookups. Of these lookups 53 select an English copy and 3,019 keep the original destination.

Run from the project root with the local database, ROM, assemblers and emulators. The final command checks saved standalone evidence.

```sh
python3 -B -m unittest discover -s tests -p test_camp_alder.py
python3 -B -m tools.camp_alder --pulses
python3 -B -m tools.camp_alder --pulses --recheck work/camp-alder/final
```

The standalone SHA-256 is `0e489314a414fee9954c1028fb1bd9896f196056e5af63c1f480cfe6713a4794`. Combined evidence is in [the Alder camp report](../work/alder1/camp/alder.json). The [Spruce](../work/camp-alder/pulse-spruce.json) and [combined Alder](../work/camp-alder/pulse-alder.json) pulse logs include the image hashes. The shorter timing comparison remains locally under `work/camp-alder/go`.
