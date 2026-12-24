# Can we use the remaster for the SFC translation?

**Yes. Keep the official English as the starting script and use Japanese SFC Rev 1 to decide what belongs in the game.** The pilot connects both languages to live SFC scenes, including a conditional name and two different continuations. The biggest immediate constraint is storage. Across the seven opening passages, the English estimate is **333 bytes for 138 bytes of original text**. Two complete events now rebuild at their original addresses. A [relocation trial](relocation.md) also runs the Japanese room event from a second bank.

This assessment covers the supplied remaster files. Their exact commercial build number remains unknown. The replays verify Japanese behavior. No new English renderer, translated ROM, save compatibility or hardware result is claimed.

## What the pilot established

| Sample | Evidence | Translation decision |
|---|---|---|
| [Julian’s opening](dialogue.md), event `846` | Seven consecutive passages at lines 59172–59256. Four seeded the decoder. Line 59231 fetched Sarah’s table name or the eight-character player name. | Reuse the dialogue as a draft. Preserve the substitution when moving it into the English sentence and reflow the window. That line alone grows from 10 to an estimated 62 bytes. |
| [Katarina’s choice](dialogue.md), event `401` | Prompt 62400 and options 62406 and 62408. Both outcomes were replayed. One target calls `40D` and the other continues inline. | The meanings match. Each English option models at 22 bytes against 10 and 8. Keep both destinations and the selection order. The name and choice tests are separate scenes. |
| [Townsman](dialogue.md), events `716`, `71B`, `71C` | All three state-dependent replies have English counterparts. The first Japanese line wraps automatically. The fixture selects the event and story flag. | Preserve the three conditions and test English wrapping independently. Reach the actual speaker in normal play before approving the scene. |
| [Sinon tavern](tavern.md), event `84A` | Six routes confirm two beginnings and a shared ending for 59720. Thomas replies at 59783. The next conversation diverges. | Use a conditional nickname or player name and keep Ellen’s variable. Share Thomas’s reply. Test each continuation independently. |
| [Tomahawk](skill-help.md) | SFC skill 56 points to help 39. Remaster ID 57 describes the same move. One attack cost 1 WP and hit the selected fairy. | Keep the name. Shorten the remaster’s extra targeting detail to fit the two-line help panel and verify range separately. |
| [Miss and Stun](battle-graphics.md) | System entries 315 and 317 agree with the on-screen effects. The sprites share a tile. | Use the terms, then draw and test both labels together. A script edit alone leaves these graphics Japanese. |
| [Pidona Fisheries](business.md) | SFC company 89 matches remaster 90. Prompt, fee, confirmation and a contribution were traced in an isolated event. The fee is 20,400 and the listed value is 204,000. | Preserve the amounts. The name needs 16 ASCII bytes for a 14-byte slot. Description 376 has nine matching routes. Suffix 69 needs context to distinguish a contribution from a rival bid. Unlock and purchase remain untested. |

**Missing counterparts.** All selected gameplay samples have an English term, passage or contextual equivalent. Some lack a unique source ID. Elsewhere, company slot 10 and business message 375 have Japanese references with no English value in the matched records. Check whether they appear in play. Item slots 246–249 differ from the remaster entries at the proposed IDs. Preserve the SFC data until their use is known. A failed text search alone cannot establish that a passage is exclusive to either release.

## How much can be matched?

The database retains 87,246 remaster rows grouped into 5,997 script blocks. The following counts exclude 475 blocks without Japanese text. An **English lead** has a populated English text field after removing command-only blocks, numeric markers such as `@3111` and apparent Japanese text. Numbers, debug labels and fragments can still pass this screen.

| Block type | Japanese blocks | English leads | Unique SFC hit before screening | Unique with English lead | No review flags | Also has nearby support |
|---|---:|---:|---:|---:|---:|---:|
| Dialogue and other text | 4,373 | 3,418 | 1,544 | 1,060 | 824 | 473 |
| Choices | 1,149 | 1,064 | 122 | 122 | 115 | 74 |
| Total | 5,522 | 4,482 | 1,666 | 1,182 | 939 | 547 |

**Start manual review with the 547 blocks across 182 events.** Each has an ordered, nonoverlapping match nearby under the same remaster label and SFC event. The other 392 unflagged hits have less context. The 1,182 unique hits with English leads span 619 of 2,725 nonempty SFC events. Some events contain only commands. Neither a hit nor a neighbor proves that the interpreter displays those bytes. No percentage of the full SFC translation can yet be inferred.

Of 1,666 unique hits, 453 contain numeric markers, 29 lack English prose and two repeat Japanese in the English field. The remaining 1,182 include 243 flagged passages. Counting only the first issue per passage gives four overlapping matches, 39 differences in variables or commands, 199 layout differences and one automatic wrap. Lines 8006 and 54027 overlap in event `919`, as do 8008 and 54050 in `91A`. In both cases the shorter option falls inside a longer one that includes a bullet.

### Work remaining on the 4,482 English leads

| Contiguous search outcome | Blocks | What to do |
|---|---:|---|
| Unique | 1,182 | Confirm each read, speaker, route and continuation. Review flagged cases before editing. |
| Repeated or ambiguous | 540 | Use callers and scene context. Tatyana’s two Ryblov entrances have identical Japanese and different English. |
| Unknown glyph | 1,051 | Verify glyphs against the font and live fetches. Rerun alignment. |
| Unsupported command | 494 | Parse commands and alternatives. This includes the separately traced tavern block. |
| No byte match | 1,024 | Compare wording, hard breaks and changed content against a decoded SFC event. |
| Too short | 187 | Resolve within the surrounding menu or event. |
| Decoder seeds | 4 | Keep the live opening checks independent of the text used to learn the encoding. |

The 3,300 leads outside the unique set include seeds and split passages. They are a workload estimate for alignment, not a count of lines needing fresh translation. A full SFC event reader is needed to find content absent from the remaster and to distinguish display text from unused data.

## Names, menus and other sources

| SFC category | Slots | Japanese agrees and English field populated | Modeled names | Longer than slot |
|---|---:|---:|---:|---:|
| Characters | 256 | 251 | 251 | 31 |
| Companies | 203 | 159 | 159 | 67 |
| Enemies | 320 | 303 | 290 | 145 |
| Enemy skills | 256 | 227 | 227 | 107 |
| Formation skills | 64 | 60 | 60 | 34 |
| Formations | 32 | 22 | 22 | 14 |
| Items | 256 | 251 | 246 | 210 |
| Places | 256 | 89 | 89 | 47 |
| Skills | 256 | 218 | 218 | 122 |
| Teams | 16 | 16 | 16 | 15 |
| Titles | 28 | 28 | 28 | 12 |
| Total | 1,943 | 1,624 | 1,606 | 804 |

Five populated item fields still contain Japanese. Thirteen enemy names use a special accent escape. Of the 319 remaining slots outside the agreement column, 113 lack a Japanese reference, 157 lack English, 34 differ, 14 have conflicting sources and one has an unknown glyph. The 157 include 156 submap labels. Determine visibility before commissioning new translation. Some fixed names also contributed to learning the decoder.

- **Business.** Of 536 SFC messages, 255 have one Japanese text candidate and 254 of those have an English lead. Another 30 are ambiguous, 67 contain unknown glyphs, 109 are short and 75 have no match. Separate numbers and templates from prose.
- **Help.** Only 11 of 185 records have a single text match. The independent skill lookup links 145 distinct help slots to proposed remaster records with English. None of those 145 had a single text hit. Japanese names agree for 143. Only Tomahawk has a live check, leaving 144 linked skills and 40 help records outside that lookup to investigate.
- **Indexed remaster tables.** The 33 groups have 3,681 shared IDs out of 3,786, including 3,680 nonblank pairs. Six English values contain Japanese. Narrative has 579 nonblank pairs. Credits have 619 nonblank pairs out of 855 IDs. These totals overlap the comparisons above.
- **Battle and graphics.** The separate battle stream has 255 paired line positions, with Japanese characters in 112 English fields. Some are numbered placeholders. Check controls and visibility before using those positions as IDs. The two verified popup graphics provide no denominator for remaining graphics. Army screens, other effects, titles and credits still need SFC tracing.

## Storage and next decision

The [measurement code](../tools/feasibility.py) models printable ASCII at one byte per character, known pause and newline commands at one byte, and name commands at two. It excludes overlapping hits, changed command counts, unknown encodings and special characters. It models the stored name command, not the expanded name on screen. New wrapping, compression, relocation tables and font storage can all change the actual budget.

| Measured sample | Original bytes | Modeled bytes | Records over original capacity |
|---|---:|---:|---:|
| Dialogue and other text | 21,286 | 49,318 | 957 of 995 |
| Choices | 778 | 1,747 | 102 of 103 |
| Fixed names | 15,090 | 15,990 | 804 of 1,606 |

The sampled script expands from 22,064 to 51,065 bytes, about 2.31 times the original. Shorter records cannot automatically donate their unused bytes to adjacent slots. These numbers describe only the measured subset. They do not establish free ROM space or pixel fit.

**Follow-up.** The [459-byte opening](opening.md) and [70-byte room choice](dialogue.md#the-choice-in-monikas-room) bring partial reconstruction to 69,171 distinct bytes. Both still fit their original ranges exactly. Rebuilding [the complete Sinon tavern](tavern.md) adds 449 previously uncovered bytes, bringing the total to 69,620. The three measured runs after the script pools total 5,511 candidate bytes. The modeled sample grows by 29,001 bytes, leaving at least 23,490 bytes to cover elsewhere under that model. The [font trial](dialogue-font.md) fits the three English lines in the room menu. The [temporary cartridge](english-cartridge.md) renders those lines in Mesen. The [storage audit](storage.md) extends these estimates to whole event copies, a possible directory and font masks. Full-game storage and layout remain open.

## Reproduce the assessment

```sh
python3 -m tools.build
python3 -m tools.assessment
python3 -m tools.review --flag reference_token --limit 3
python3 -m tools.review --flag overlap
python3 -m tools.review --line 59720
python3 -m tools.regression --dialogue --battle --business --cores --jobs 3
```

The [regression guide](regression.md) covers optional fan comparisons. The builder writes the counts under `feasibility` in `work/report.json`. The offline `work/feasibility.html` lets you expand each group to inspect every unique match. Keep it private because it includes both language columns.
