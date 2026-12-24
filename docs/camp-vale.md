# Monika introduces her escort

[Compare the camp windows](../work/camp-vale-review.html) · [Mikhail’s view in Vale](../work/vale2/camp/mikhail/sinon.png) · [Builder and verifier](../tools/camp_vale.py) · [Place renderer](../asm/camp_vale.asm) · [Tests](../tests/test_camp_vale.py)

Line 60888 answers the question about the travelers behind Monika. The lower window now shows the Steam text in Bold. The earlier question in the upper window remains in Japanese.

| Row | Text | Pixels | Blocks |
| --- | --- | ---: | ---: |
| 1 | Brave heroes who | 95 | 6 |
| 2 | risked life and limb to | 115 | 8 |
| 3 | escort me from Sinon. | 116 | 8 |

The window holds nine 16-pixel blocks per row. The final three blocks come from the live place lookup. The builder composes the entire third row together, then splits it at pixel 80. This keeps letter spacing across the boundary. The renderer requires event 852, the correct bank, event end, saved cursor, length, spelling and current character index. The game still reads place slot 10. A different spelling falls through the previous renderer chain.

The English sentence puts Sinon at the end. The game therefore looks up the name 19 frames later. Nineteen ordinary blocks, two line breaks, five dispatches for the place and four padding dispatches keep the total at 30 frames. The input wait and all following script addresses stay in place.

## Controller routes

Snes9x starts from power-on and blank FF save data for each comparison against Ridge. The verifier checks 71,020 paired interpreter samples, models the two sequences inside the speech and accounts for the earlier script prefix moving by 74 bytes. The second Julian route delays a later button press.

| Hero | First frame of pause | Resume |
| --- | ---: | ---: |
| Mikhail | 6,304 | 6,331 |
| Julian, both schedules | 25,624 | 25,651 |
| Khalid | 23,374 | 23,401 |

The 95 other screenshot pairs match byte for byte. In the four changed pairs, the verifier checks every foreground pixel of the 144 × 48 dialogue area and requires identical pixels outside it.

## Assisted checks

The [Mesen fixture](../tests/mesen/camp_vale.lua) redirects interaction 406 in Katarina’s room into event 852. The other two cases temporarily change Monika’s name during lookup to check that the earlier greeting, later warning and nested request still choose the intended renderer. They leave the place table unchanged.

The game reads Sinon into RAM on frame 8,989 in Ridge and 9,008 in the translation. The name expands as three native glyphs in Ridge and three Bold blocks in the translation. Both reach the same input wait at frame 9,016 and resume at 9,162. The verifier checks the tile map, tile patterns and visible ink of page 6 at frame 9,028. The other 34 page snapshots and the guard snapshot must match. The [storage watch](../tests/mesen/camp_vale_space.lua) checks that the default Ridge replay never reads or executes the proposed allocation or its HiROM mirrors. This covers that route only.

## Storage and reproduction

Event 852 moves from ED:6326 to ED:62DC and ends at ED:6A92 as before. The new renderer and masks fit within ED:9A00–9B3F. The 52 scripts contain 110 translated passages with 1,392 markers. The seven tracked gaps retain 3,652 bytes in total. Only 732 bytes remain immediately before this script.

Run the isolated comparison from the project root with the project’s local inputs, configured emulators and assembler.

```sh
python3 -B -m unittest discover -s tests -p test_camp_vale.py
python3 -B -m tools.camp_vale
```

To verify a saved standalone run, use `python3 -B -m tools.camp_vale --recheck work/camp-vale`. The combined build uses the same verifier with Ridge as its parent and Vale as its trial. The standalone trial SHA-256 is `b00107f1cade388f071d7687d0b606462eef7a86f511200267ad9ab2bc7996ff`.
