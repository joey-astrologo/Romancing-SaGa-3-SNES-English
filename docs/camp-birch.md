# Mikhail warns Monika

[Compare the screenshots](../work/camp-birch-review.html) · [Builder and verifier](../tools/camp_birch.py) · [Name guard](../asm/camp_birch.asm) · [Tests](../tests/test_camp_birch.py)

At the war camp, Mikhail has vouched for [Count Leonid](camp-willow.md) and Monika has agreed to go. Line 61003 now gives her one last warning before the party starts to leave.

> Monika, be careful.<br>
> I wouldn't want you coming back<br>
> with a thirst for blood.<br>
> Go and make your preparations.

The Steam script expands this exchange to three pauses, including a joke about avoiding sunlight. The translation keeps the SFC’s two pauses, the Japanese caution to take care, and the image of a thirst for blood from Steam. Mikhail addresses Monika directly. The SFC actor lookup moves to the beginning of the sentence.

## Names and timing

The [guard](../asm/camp_birch.asm) requires event 852, its end address, a first-level lookup and the exact saved return for slot 06. The existing greeting code checks the name and chooses Bold for the default or native characters and comma for an edit. Edited names in these checks use SFC character bytes. Name entry itself is outside this test.

The first pause follows 35 frames with the default and three-byte names. An eight-byte edit takes 40 frames on both cartridges. The second part always takes 15 frames. Four one-frame skips before the first pause and three before the second preserve the original input timing. The longest edited name finishes the first row in 12 of 14 available blocks. The remaining three rows use 11, 8 and 11 blocks.

## Controller checks

Four Snes9x pairs run from power-on with blank FF save data. The verifier checks both pauses and advances, each script and WRAM instruction in the speech, the surrounding field trace and the destination. The Julian variants differ in a later button press. Together the pairs cover 71,020 sampled frames and 143 screenshot pairs. Of those pairs 135 match byte for byte. The other eight have new lettering checked against the font and require identical pixels outside the translated rows.

| Route | First pause | Advance | Second pause | Advance |
| --- | ---: | ---: | ---: | ---: |
| Mikhail | 6,912 | 6,931 | 6,946 | 6,961 |
| Julian, both schedules | 26,232 | 26,251 | 26,266 | 26,281 |
| Khalid | 23,982 | 24,001 | 24,016 | 24,031 |

The separate Mesen comparison of Mikhail’s first 6,400 frames against the pilot covers the beginning of the camp conversation. All 172 expected draws were observed, including the 11 greeting blocks that now use the additional bitmap.

## Assisted checks

The [Mesen fixture](../tests/mesen/camp_birch.lua) redirects an interaction in Katarina’s room to event 852. The two edited cases temporarily substitute a three-byte or eight-byte name during actor lookup, then restore WRAM. Each pair runs for 16,500 frames. The first pause starts at frame 11,364 or 11,369 with the eight-byte name. All advance at 11,502, reach the next input at 11,517 and close at 11,682.

The verifier checks exact buffer contents, glyph and return addresses, dispatches, tile maps, patterns and visible letters on pages 17 and 18. The other 33 page snapshots and the guard snapshot must match. It also checks the earlier name expansions, escort scroll, inventory grants and nested return.

## Storage

Event 852 grew by 132 bytes and now occupies ED:5FBF through ED:6A91. The first 65 bytes are in the existing ED:5C00–5FFF extension. The rest uses the regular region that starts at ED:6000. The [allocator](../tools/camp_next.py) splits only this event for accounting and overlap checks. The engine still reads one contiguous script. Its existing dispatcher selects the bitmap by the address of each draw. An additional [Mesen watch](../tests/mesen/compatibility.lua) checks the new prefix and corresponding bitmap reads. The greeting made exactly 11 calls to the overflow routine and 11 matching bitmap reads on Mikhail’s route.

The 47-byte guard begins at ED:97C0. A [passive read and execution watch](../tests/mesen/camp_birch_space.lua) found no access to the new prefix or ED:97C0–97FF on the default Willow room replay, including HiROM mirrors. This covers the tested route. Six tracked gaps total 2,855 bytes, including 959 immediately before event 852. There are 116 translated passages across 52 scripts, with 1,525 regular markers and 75 additional markers. The probes also check 3,072 selector lookups.

## Reproduction

Use the local game inputs, assembler and emulators from the project root.

```sh
python3 -B -m unittest discover -s tests -p test_camp_birch.py
python3 -B -m tools.camp_birch
python3 -B -m tools.camp_birch --recheck work/camp-birch
```

The last command rechecks saved standalone evidence. The dialogue-only SHA-256 is `0f9b3e69f1cdbcaa6060772962cc4531577218175847f018f6f104bf5dd6c18c`. The integrated comparison uses the same verifier with Willow as its parent.
