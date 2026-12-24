# Thomas and the trip to Podorui

[Compare the room captures](../work/camp-hazel-review.html) · [Builder and verifier](../tools/camp_hazel.py) · [Tests](../tests/test_camp_hazel.py)

The party has received Mikhail’s supplies. Julian’s route jumps to [event 854](camp-alder.md), but one branch of 853 stays with Thomas. This pass translates the three speeches leading into his existing aside about needing to convince himself.

| Steam line | SFC window |
| --- | --- |
| 61239 | Can we really<br>do this,<br>Thomas? |
| 61252, first pause | Worried? You? That's new! |
| 61252, second pause | Our trek to Podorui<br>is long, but we'll be fine.<br>There are few monsters. |
| 61252, third pause | You've got this! |
| 61274 | Right. Thanks,<br>Thomas. |

The short opening asks whether the party can handle the journey. Thomas teases his friend and reassures them. The middle reply keeps the long journey from the Japanese script and the few monsters mentioned in both sources. It omits a judgment about road conditions because the two versions describe them differently. The SFC uses three pauses for this reply. The first row stays visible when the next three appear. The final encouragement scrolls the first row off the top.

## Live names and spacing

Both calls to character 03 and the intervening call to place 0B are intact. The script obtains the names at run time. [The reader](../asm/camp_hazel.asm) checks the surrounding event, script limit, return address, name length and bytes. A matching default reuses existing Bold graphics with a 32-byte ending for each use. This allows both “Thomas?” and “Thomas.” without changing other scenes. The Latin keyboard renderer adds the appropriate punctuation to edited names. Native edits keep their glyphs and omit the English punctuation.

The first draft’s “The trip to” left seven blank pixels before Podorui. “Our trek to” uses two more pixels in the same four blocks. Podorui still starts at the original block boundary. The verifier checks the white pixels on the actual screen before and after the scroll, including the three five-pixel word gaps. The [earlier spacing comparison](../work/hazel-camp/spacing.html) shows the alternatives as mockups. The [captured Hazel window](../work/hazel2/camp/default-trial/page32.png) shows the implemented wording.

## What the replays establish

[The Mesen fixture](../tests/mesen/camp_hazel.lua) redirects a room interaction in Katarina’s opening to event 852. The original script calls 853 and follows its Thomas branch. The surrounding scenery and window locations belong to this assisted room. The default run leaves the character selection and name untouched. Four other runs temporarily substitute player 03 and the selected name during each Thomas lookup, restoring both on return. These edits bypass keyboard entry. The location call runs without a substitution.

Five comparisons cover Thomas, Luna, eight wide Latin letters, three native characters and eight native characters sharing the full default four-byte prefix. Both cartridges must read the same live bytes, select the expected renderer, keep the saved caller and follow the same command schedule through all 5,454 paired interpreter records. The verifier checks the item grants, the previous Monika name path and every tile of pages 30 through 34. All 30 other page dumps and the separate guard window match Alder in each pair.

| Default Mesen scene | First wait frame | First command after A |
| --- | ---: | ---: |
| Question | 14327 | 14382 |
| Thomas’s reaction | 14396 | 14562 |
| The journey | 14599 | 14742 |
| Encouragement | 14751 | 14922 |
| Thanks | 14946 | 15102 |

The question and thanks move one frame earlier for a three-byte name or four frames later for an eight-byte name on both images. All five runs return from 853 at frame 15288.

Six Snes9x controller runs from power-on provide regression coverage for other paths. Mikhail, Khalid and four schedules for Julian contribute 115,620 paired field samples and 231 screenshot pairs. The verifier accounts for 853’s new end address and the move of 859, then checks every tracked state and requires identical images. These routes do not reach the Thomas exchange on the original camp map.

## Storage

The 853 copy now occupies 784 bytes at EF:7414 through EF:7723. The three lookup commands start at EF:75CA, EF:7619 and EF:76C3. The changes add 191 bytes with the same number of instructions in each section. Eight other event copies move forward 191 bytes. The 114-byte 5F4 copy moves to EF:892C through EF:899D, immediately after 854. Their contents stay intact.

The reader and suffix graphics occupy 448 bytes at EF:8C40 through EF:8DFF. A reserved interval excludes this code from the script space calculation. The main EF pool retains 32 free bytes and the secondary EF pool retains 674. The earlier E3 keyboard fallback points to the new punctuation check. The original guard remains 189 bytes and its expanded variant 200 bytes.

Fifty new markers bring the total to 1,704 across 124 passages and 53 translated events. The main pools contain 1,581 markers. The overflow pools contain 123, including the nine moved with 5F4. Separate CPU checks cover the marker maps and all 3,072 directory lookups.

## Reproduction

Run from the project root with the local game inputs, message database, assemblers and emulators. The last command checks the saved standalone captures.

```sh
python3 -B -m unittest discover -s tests -p test_camp_hazel.py
python3 -B -m tools.camp_hazel
python3 -B -m tools.camp_hazel --recheck work/hazel-camp/final
```

The standalone SHA-256 is `34810d83078b59011128d95f10b551b64f1b776279f5a76128676a516bea8974`. The [integrated comparison](../work/hazel2/camp/hazel.json) uses the same Alder controls.
