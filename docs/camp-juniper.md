# Juniper · The war council

[Read all 40 field screenshots](../work/camp-juniper/index.html) · [English replay report](../work/camp-juniper/34d07bcb/capture/field.json) · [Japanese replay report](../work/camp-juniper/field/field.json) · [Compiler and verifier](../tools/camp_juniper.py) · [Tests](../tests/test_camp_juniper.py)

This **8 MiB experiment** puts all 13 Steam messages in event 858 into the two playable opening routes. Start as Mikhail to see the entire conversation. Khalid sees the shared exchange and leaves before the final three speeches. The gallery shows cold boots in Snes9x with controller input, including Khalid’s forest battle. No memory edits or forced branches were used.

The English image with the MP changes has SHA-256 `34d07bcb2c80dfa50196be732a2903d269082e254abd1177023133d2b14c86f7`. The standard cartridge still uses the Japanese event.

## Source and review notes

The compiler reads the Japanese and English cells for `openg20` from the local archive database in read-only mode. It checks the source digest before deriving rows from word counts. Spaces and line breaks can move to fit the SFC window. All words, capitalization, apostrophes, punctuation and 23 Steam pause commands are preserved. The compiler resolves name directives from the English slot table. The verifier checks the exact packed rows, decodes the static ink, validates the live masks and then independently compares the visible text in the emulator to Bold glyphs.

Two expressions deserve later editorial review. They remain as printed in Steam.

| Line | Source wording | Reason to review |
| --- | --- | --- |
| 61531 | “Wouldn't've hurt” | Double contraction |
| 61644 | “despite no affiliation for our homeland?” | Unusual preposition |

At 61588 the Japanese event addresses the baron by title. Steam English explicitly requests NPC slot 30, Godwin. The English script uses that live slot again and displays “Godwin would not have had the courage to start the rebellion.” This follows the remaster’s English even where the Japanese name token differs.

## Windows and timing

The first ten messages are shared. The game keeps 61539 visible under the reply at 61543. The verifier checks both speakers there, at 61516, and throughout all three stops of 61568. Long pages scroll the earlier lines upward. The last cell of each row stays free for the arrow. At the second page of 61617 the original `2B 20` timer holds for 68 sampled frames and closes automatically. The gallery captures each stop one frame before the end of its observed interval.

| Check | Mikhail | Khalid |
| --- | ---: | ---: |
| Enter 858 | 7404 | 24475 |
| Stops including the timed close | 24 | 16 |
| Distinct new glyph markers observed | 385 | 294 |
| English field samples | 4,710 | 22,370 |
| Event, map, movement or activity transitions | 12 | 1,660 |
| External cursor transitions | 1,164 | 2,487 |
| Dialogue screenshots checked against the font | 24 | 16 |
| Other screenshots identical to the original control | 5 | 10 |
| Last recorded frame | 10210 | 27870 |

Both English replays agree with the original Japanese field traces up to 858. On the fixed 30-frame input schedule the shared branch runs 254 frames later. Mikhail calls 85A at frame 8928. Its next input reduces the difference to 240 frames. After his additional dialogue the final B39 call runs 390 frames later than the Japanese one. Khalid selects 859 at 25807 and reaches 85A at 26041. His later dialogue runs 270 frames after the original. For one map transition on his route the offset briefly reaches 255 frames. All event, movement, activity and external cursor transitions occur in the original order. Both routes finish idle in map 262.

The comparison aligns later screenshots to the same scenes. In particular Khalid's frame 26909, normally used to capture 61751, now shows 61709. The verifier compares it to the original 61709 and checks 61751 separately at 27179. These results cover the sampled controller schedules and state fields. They do not establish equal random state or test every possible input edge.

## Storage and branches

The [Japanese copy experiment](../tools/juniper_bank.py) first moved the original 643 bytes from FC:2B6E–2DF0 to 42:4000–4282. Expanded Rowan `885321eb…` and the moved copy `a03f5653…` matched for 26,420 samples after mapping the 2,634 cursor observations within 858. All 42 screenshots, including 27 Japanese dialogue stops, matched exactly.

The English event uses 2,128 bytes at 42:4000–484F inclusive. The bitmap marks 385 operand positions. The final branch at 42:4679 checks flag 34 for Khalid. Mikhail calls 85A at 42:4680 and returns to 42:4682 with the original event limit restored to 4850. The selected event identifier still reads 85A. After the last speech the call at 42:484C returns to 42:484E. The checks follow the cursor and saved limit across both calls.

The [name reader](../asm/camp_juniper.asm) uses the fallback jump at FA:5B00. It forwards other banks to ED:97C0 and checks the saved 858 limit, return cursor, native bytes and draw offsets before replacing a name. The code occupies 255 bytes at 45:0200 and its 21 masks occupy 1,344 bytes at 45:0400–093F. The masks include adjoining punctuation and any letters sharing the name’s final 16-pixel block.

| Steam line | Lookup | Return | First WRAM frame for Mikhail | First WRAM frame for Khalid |
| --- | --- | --- | ---: | ---: |
| 61507 | Brother · 4A FC | 42:4093 | 7656 | 24727 |
| 61516 | Loanne · 3B 08 | 42:40D4 | 7701 | 24770 |
| 61551 | Godwin · 4A 30 | 42:41BE | 7938 | 25008 |
| 61588 | Godwin · 4A 30 | 42:448A | 8259 | 25329 |
| 61644 | Khalid · 4A 04 | 42:4689 | 9729 | — |

Khalid is an NPC when Mikhail addresses him. A player controlling Khalid has already left this script at the 859 branch. These recordings therefore exercise slot 04 in its NPC role only. The default name masks require the exact native bytes. A custom player-name substitution at this line has no natural route in this test.

## Reproduce

Run `python3 -B -m unittest tests.test_camp_juniper` to check the archived messages, encodings, hooks, source guards and schedule. With the local ROM, archive database, assembler and recorded screenshots available, the following rechecks both experiments and regenerates the gallery in memory.

```python
from tools import camp_juniper as camp, juniper_bank, juniper_checks, rowan_build
from tools import regression as r

row = rowan_build.build()
original, moved = juniper_bank.relocate(row)
english = juniper_checks.english(row, mp=True)[0]
root = r.WORK / "camp-juniper"
jp = root / "field"
en = root / "34d07bcb" / "capture"
print(camp.verify(jp, original, moved))
print(camp.verify_english(en, jp, original, english))
page = camp.gallery(en)
```

To repeat the emulator runs, choose two fresh output directories and call `camp.capture(jp, original, moved)` and `camp.capture_english(en, english)` before the checks. The earlier shortened trials remain separate under `work/camp-juniper/340b64f9` and `work/camp-juniper/da2618f6` for diagnostics.
