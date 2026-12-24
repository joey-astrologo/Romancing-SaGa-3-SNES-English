# The three other routes out of the war camp

[Read-only survey](../tools/camp_branches.py) · [Offline tests](../tests/test_camp_branches.py) · [Thomas route](camp-hazel.md) · [Julian route](camp-alder.md)

Ellen, Sarah and Monika have **six speeches across three scripts** at the end of the 853 exchange. Each Steam Japanese message re-encodes to exactly one contiguous span in the Japanese Rev 1 event banks. Those matches include all the line breaks, waits and name commands. The Steam labels and adjacent branch conditions agree with the SFC destinations. The script matches are strong. The wording and placements below are proposals for testing.

## How the route is chosen

Command `33` compares a packed flag against an inclusive range at C0:2F5F. In all six tests the range byte is CC, so the chosen nibble must equal hex C. C0:370D reads even flags from the upper half of a byte and odd flags from the lower half. A match transfers to the event ID in the next two bytes. A miss skips that ID. The first matching test wins.

| Source | SFC test | Flag | WRAM nibble | Steam lines | Destination |
| --- | --- | --- | --- | --- | --- |
| 852 | FC:2853 | 35 | 7E:F484 low | 61120–21 | Mikhail → 858 |
| 852 | FC:2858 | 34 | 7E:F484 high | 61122–23 | Khalid → 858 |
| 853 | FC:2937 | 36 | 7E:F485 high | 61219–20 | Monika → 857, openg15 |
| 853 | FC:293C | 30 | 7E:F482 high | 61221–22 | Julian → 854, openg12 |
| 853 | FC:2941 | 31 | 7E:F482 low | 61223–24 | Ellen → 855, openg13 |
| 853 | FC:2946 | 32 | 7E:F483 high | 61225–26 | Sarah → 856, openg14 |

After both 852 tests miss, the call at FC:285F saves FC:2861. This is `<openg11>` at Steam line 61125. The four 853 tests follow the supplies exchange. The analysis assumes the script reaches those tests. The inventory grants earlier in 853 have their own possible transfers. If all four tests miss, execution continues at FC:294B in 853. Steam line 61227 identifies Thomas. This fallback does not test for Thomas explicitly.

The three transfers to 855–857 share the saved 852 return. Each script ends after movement commands without a new event call, jump or explicit return byte. Preserve the exclusive end address for each copy. A name substitution inside one of these branches temporarily takes the second return slot.

### Existing traces

The [assisted room trace](../work/hazel2/camp/default-trial/calls.tsv) reaches the relocated 853 call at ED:6A81 on frame 13809. Frames 14226 through 14229 reach EF:756C, EF:7571, EF:7576 and EF:757B in sequence. All four have depth 1, saved cursor ED:6A83 and limit 6A92. Frame 14230 falls through to EF:7580. The [Julian control trace](../work/hazel2/camp/julian-base/trace.tsv) reaches the first two checks at 26995 and 26996 and selects 854 at 26997. Neither capture enters any of the three proposed branches. No emulator was launched for this survey.

A controlled test can borrow [Spruce's approach](../tests/mesen/camp_spruce.lua) by changing just the required nibble at the gate, preserving its neighbor and restoring the byte at selection. Check the destination, depth, saved 852 cursor and eventual continuation there. A fixture that enters 855, 856 or 857 directly would miss the shared caller. Screenshots on the real camp map still require a controller run for each route.

## Script evidence and windows

Addresses below are Japanese CPU addresses in bank FC. End addresses are exclusive. Each slash represents one explicit `24`. A vertical gap between halves of 61412 is a wait followed by another `24`. The marked names are live instructions.

| Event | Steam line | Span | Japanese rows | Wait `2C` | Steam English pauses |
| --- | ---: | --- | --- | --- | ---: |
| 855 | 61373 | 2A96–2AA7 | 大変なことに / なっちゃったわね | 2AA6 | 3 |
| 855 | 61383 | 2AB2–2ABB | 行くわよ、[02]。 | 2ABA | 1 |
| 856 | 61412 | 2AE6–2B0D | 人生が変わっていく / 瞬間を感じる。<br>もうきのうまでの / 私じゃない！ | 2AFB, 2B0C | 4 |
| 856 | 61425 | 2B13–2B1D | 行くわよ、 / [02]！ | 2B1C | 1 |
| 856 | 61436 | 2B25–2B2A | ハーイ！！ | None | 0 |
| 857 | 61458 | 2B4E–2B65 | 御武運を / お祈りしております、[FC]。 | 2B64 | 1 |

* **855** places two 9 × 3 windows in slot 0 using `3C 0A 01 23` and tail `4F 30 0C 04`. The origin in the tile map is (10, 1). The inner offset of template 23 is (2, 1), giving a nominal text origin of (96, 16) pixels. Steam requests `0A 00 23` and `10 04` instead. Preserve both SFC placements. The route and second line strongly indicate Ellen addressing Sarah, but the two active special-window commands do not supply a speaker ID. Avoid adding a speaker label.
* **856** uses slot 1. The `4D` preset and `4B 07 29` select Sarah's 9 × 3 window. The line breaks are at 2AF1, 2AFC and 2B05. The first wait leaves two rows visible. The next row starts after the wait, and the fourth scrolls away the first. The second wait should still show the second row of the first half. The next speaker is Ellen (`4B 06 29`). The reply uses `4B 07 4F 1B 4F 33 29` and a small 7 × 1 moving window. Its five glyphs go directly into `40 00 06 17 20`. There is no explicit close or input wait after the reply.
* **857** uses `2B 20` before speech, then `4F 24 4D 4B 08 29` for Monika in slot 1. Keep the timed delay separate from the later input wait. Its 9 × 3 text contains just one explicit break at 2B55. The stock renderer reaches row three by wrapping before the name. An English draft should insert the second break explicitly.
* For 856 and 857, the selected map object, camera and direction affect placement. All four medium templates 0C–0F allow 144 × 48 pixels, and all four small templates 1C–1F allow 112 × 16. The text dimensions are stable even when the screen origin varies. The [window analysis](batch.md) describes these records at FD:EB00.

### Names

Command `4A` at C0:3188 compares the operand against the current player ID in 7E:F000. A match reads 7E:F300. Otherwise it uses an eight-byte character slot from FD:1480. The reader stops at padding and copies a name to 7E:D56D for rendering.

| Call | Saved next cursor | Source under the expected protagonist |
| --- | --- | --- |
| FC:2AB7, `4A 02` | FC:2AB9 | Ellen's route reads Sarah from FD:1490, bytes `8C A8` |
| FC:2B19, `4A 02` | FC:2B1B | Sarah's route reads the player's name, including edits |
| FC:2B61, `4A FC` | FC:2B63 | Monika's route reads お兄様 from FD:1C60, bytes `55 21 29 ED` |

Both Steam character sources agree on Sarah. For FC, the archive field is empty and Unity supplies **Brother**, as in [the earlier camp exchange](camp-maple.md). The fixed form of address is separate from Mikhail’s name. The name call consumes three Japanese glyphs encoded in four bytes. The database marks 61383 and 61425 for reflow. It still reports one exact candidate for each.

## Proposed English and costs

Each row below fits by static Bold metrics. The dispatch count covers only the text, explicit breaks and suggested skips in the indicated interval. Waits and live calls stay in their original sequence. Matching counts alone cannot establish frame timing, polling or safe name spacing.

| Line | Draft, with live names shown at their defaults | Static widths in pixels | Dispatch budget |
| --- | --- | --- | --- |
| 61373 | Oh, great. Serves us<br>right for meddling. | 109, 97 | 7 + break + 7 = 15 |
| 61383 | Come on,<br>Sarah. | 48 before name | 3 + break + 1 skip, then name and punctuation |
| 61412 first | I knew it! My life would<br>change for the better! | 124, 118 | 8 + break + 8 = 17 |
| 61412 second | I'll show Sis that<br>I can stand on my own! | 91, 122 | break + 6 + break + 8 = 16 |
| 61425 | Let's go,<br>Sarah! | 47 before name | 3 + break + 2 skips, then name and punctuation |
| 61436 | Okay, Sis! | 53 | 4 + 1 skip = 5 |
| 61458 | I pray fortune smiles<br>on you in battle,<br>Brother. | 112, 86, 45 | 7 + break + 6 + break = 15 before name, then 1 skip |

**Editorial decisions.** 61373 condenses the Steam joke about sticking their noses where they do not belong. 61383 drops the Steam `<Sigh>` cue. Keeping the literal cue and moving Sarah to her own line would take seven dispatches before the name, two more than the SFC allows at the original count. The first half of 61412 keeps Sarah’s conviction that life will change for the better. The second keeps the wish to show her sister she can stand on her own. This omits the explicit chance meeting and the phrase about being a little girl. Lines 61425 and 61436 preserve the English wording. The prayer in 61458 replaces “I will pray” with “I pray” to fit the pre-name dispatches.

**Name spacing requires a live check.** The two Sarah draws at FA:5A00 exactly match the existing 31-pixel Bold name. Both punctuated versions measure 34 pixels. The cost estimate uses the existing dispatch after each name for a separate punctuation block. Check its gap with both default and edited names. Eight native characters and eight wide Latin characters should each be tested for wrapping. If that gap is too large, consider adding punctuation inside the existing Latin name renderer for these two saved cursors and skipping the punctuation block. The 45-pixel “Brother.” fits three draws. Its first 160 bytes match Hazel at ED:9E00. The final 32 bytes need their own ending or an equivalent verified change on copy.

## Tentative storage on 4 MiB Hazel

The [Hazel](camp-hazel.md) image (`7f851916…`) leaves 674 bytes free between the copy of 5F4 and the 853 reader. The estimates include three bytes per skipped dispatch, the complete movement sequences and the original live commands. The selector would need three more seven-byte records, a regenerated grouped index and a check of all 3,072 resolutions.

| Event | Source interval | Proposed interval, exclusive end | Draft bytes | New draw markers |
| --- | --- | --- | ---: | ---: |
| 855 | FC:2A7A–2AC9 | EF:899E–8A2C | 142 | 18 |
| 856 | FC:2AC9–2B2F | EF:8A2C–8B1D | 241 | 38 |
| 857 | FC:2B2F–2B6E | EF:8B1D–8B8B | 110 | 13 |

This leaves 181 bytes before EF:8C40. Additional renderer code, graphics or different wording would change that budget. The estimates neither reserve space nor modify a build.

## Recheck locally

The first command checks the ROM, read-only message database, control flow, slots, dimensions and estimates. The second additionally checks the existing 4 MiB Hazel image, directory, name masks and available space. Omit the optional argument for a source-only report.

```sh
python3 -B -m unittest tests.test_camp_branches
python3 -B -m tools.camp_branches --hazel work/hazel2/test.sfc
```
