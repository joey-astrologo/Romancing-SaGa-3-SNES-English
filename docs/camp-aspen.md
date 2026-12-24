# Spacing around Monika’s name

[Compare the four screens and edited names](../work/camp-aspen-review.html) · [Builder and verifier](../tools/camp_aspen.py) · [Tests](../tests/test_camp_aspen.py)

The [Birch camp reader](../work/birch-camp.html) showed large gaps around Monika’s name. Her three Japanese characters trigger three 16-pixel draws. The English letters occupy less space, and the following phrases included another space. Aspen keeps the same live character lookup and uses the spare pixels inside those draws.

| Reader screen | Line | Text at the join | Birch blank columns | Aspen blank columns |
| --- | ---: | --- | ---: | ---: |
| 4 | 60876 | Monika, you risked | 14 | 5 |
| 10 | 60918 | Monika, I do not wish | 14 | 5 |
| 13 | 60937 | Monika further north to | 17 | 4 |
| 26 | 61071 | of guarding Monika. | 11 | 6 |

The counts measure the empty columns between foreground letters. The first three rows keep the original words. The new ending on screen 26 reads “Surely the four of you are capable of guarding Monika.” That places the end of “guarding” closer to the name while keeping the final period and the time of the lookup.

## How the text fits

For the first three examples the six Bold letters have one extra pixel between them. The version without a comma on screen 13 starts four pixels farther right. In the comma version the same letter spacing also appears in the opening greeting, the question about Count Leonid and the departure warning. Only two existing sets of name graphics change. The other Bold characters and the native edited-name renderer remain intact.

The first block of each revised phrase starts with a space clipped off the left edge. This keeps the encoded length constant. Thirty-one marked draws and a line break are checked at their old and new positions. The event entry, four name addresses, script sizes, bitmap capacity and input schedules stay fixed. The preview still covers 116 passages across 52 scripts. This pass adds no ROM allocations or new assembly code.

## Verification

Four pairs of Snes9x runs start at power-on with blank FF save data. They cover Mikhail, Khalid and two Julian input schedules. The verifier compares 71,020 field samples including pauses and transitions. It checks the changed lettering on 64 of the 143 screenshot pairs and requires byte-identical files for the remaining 79. The revised rows must match the expected foreground exactly, with no pixel changes elsewhere on the screen. The separate Mesen opening check pins the updated block addresses and opcodes on Mikhail’s route.

The [Mesen fixture](../tests/mesen/camp_aspen.lua) redirects an interaction in Katarina’s room into event 852. In addition to Monika’s default name, it tests a three-byte change and an eight-byte name beginning with the original three bytes. These cases temporarily substitute WRAM during lookup and bypass name entry. Each pair covers 16,500 frames.

The assisted checks follow all four name buffers through the native or Bold renderer and back to the script. They compare both versions’ instruction traces, inventory, scrolls, waits, tile maps and tile patterns. For nine pages per case, the verifier checks the name rows and requires unchanged neighboring dialogue pixels. Animated scenery above the assisted dialogue window is excluded from the screenshot comparison. Edited names still use the native punctuation and the game’s fixed-width slots. On screens 4 and 10 the native comma leaves 18 blank columns for the three-byte edit and 12 for the eight-byte edit. This is four fewer than in Birch. On screen 13 the edited gaps measure eight and two columns respectively. Screen 26 leaves six columns in both cases. The default-name results in the table apply to the English spelling only.

## Reproduction

Run from the project root with the local game inputs, assemblers and emulators. The final command checks the saved standalone captures.

```sh
python3 -B -m unittest discover -s tests -p test_camp_aspen.py
python3 -B -m tools.camp_aspen
python3 -B -m tools.camp_aspen --recheck work/camp-aspen
```

The dialogue-only SHA-256 is `cac6813eb11c8256015a980d9a0d200998d93595a3b6ba4eca896294fcb57c7b`. The integrated comparison uses the same verifier with Birch as its parent.
