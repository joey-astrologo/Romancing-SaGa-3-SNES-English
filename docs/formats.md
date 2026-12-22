# Data and ROM map

All ROM addresses here are hexadecimal file offsets in the headerless Rev 1 image. Ranges exclude the final address. The build records hashes in the inputs table. The byte counts and conclusions apply to these files.

## Remaster

The Unity reader handles serialized file version 17 with stripped type trees. It preserves the selected class 49 TextAssets, their path IDs and byte offsets in `assets`. The `events` table stores each script row with the original text, label, command and language fields. The appended item list has a different layout and is retained as raw rows. Adjacent text cells are grouped to handle independent language wrapping. Option commands begin new groups. Check `messages.ja_cells` and `en_cells` for the original arrays. The display fields omit comments.

The [tavern comparison](tavern.md) pairs the six alternatives of remaster line 59720 by route tag. Each entry in `route_dialogue` records two file offsets for the same sentence plus the first subsequent event. Keep these split spans separate from contiguous `event_matches`.

The THDR header gives the archive count and 16-byte unit. TFIL records use three little-endian 32-bit values for key, offset in units and byte length. The reader checks every range and the final aligned size. The archive table maps keys to byte ranges and identified text streams.

The group indexes encode the final ID followed by sparse ID and cumulative byte-end pairs. Ends continue across groups. A missing language is SQL NULL. Narrative records have their own 16-bit count and explicit IDs. Credits have tab-separated IDs. Battle message line numbers are provisional associations by position. Group labels are working names. See `tools/remaster.py` for the archive keys.

## SFC

The routine near `001B4C` selects bank FA plus the high bits of the event number and indexes the end table using the low ten bits. The first event starts at bank offset 0800. Each subsequent event starts at the previous end. Preserve empty events. Physical banks 3A, 3B and 3C each have 1,024 little-endian words. Searches stop at each event boundary. The database uses integer event IDs. The [relocation trial](relocation.md) measures the consecutive `FF` runs after each bank’s final event. See `event_banks` in `work/report.json` for the exclusive end, candidate byte count and empty slots. Both that trial and the [opening relocation in FC](opening-relocation.md) keep the stock tables intact.

| Table | Start | Bytes per slot | Slots |
|---|---|---:|---:|
| Formations | 3D0000 | 10 | 32 |
| Items | 3D0280 | 8 | 256 |
| Enemies | 3D0A80 | 8 | 320 |
| Characters and NPCs | 3D1480 | 8 | 256 |
| Titles | 3D1C80 | 10 | 28 |
| Places | 3D1DC0 | 10 | 256 |
| Skills | 3D27C0 | 10 | 256 |
| Enemy skills | 3D31C0 | 10 | 256 |
| Formation skills | 3D3BC0 | 10 | 64 |
| Companies | 3D3E40 | 14 | 203 |
| Teams | 3D5960 | 8 | 16 |

The routines around 003228 and 00330F refer to FD1480 and FD0280. The fixed table associations use zero-based SFC slots and one-based archive IDs as hypotheses. The item, character and map tables also have Unity references by row. Their inline comments can repeat an ID. Preserve disagreements.

For techniques, [the skill lookup](skill-help.md) at 3E94C3 maps each SFC skill ID to a help slot or FF. The help index at 3D6000 contains 186 start offsets relative to 3D6200. The business index at 3D7800 contains 537 offsets relative to 3D7D00. The final word in each index marks the end of the last entry. See the readers near 0542B0 and 043AAB. [The Pidona trace](business.md) checks both the business index and the fixed company slots against the live renderer. It also documents the packed decimal fields for fees and bids.

### Room dialogue graphics

The [font trace](dialogue-font.md) confirms an index into the one-bit font at file offset `2C0000` for the 25 printed glyphs in `401`. The renderer outlines the glyphs and packs them into BG3 tiles. The red option uses a palette change. The isolated English test uses a separate pilot alphabet. No general character table for other renderers is implied.

### Complete events

The [opening event](opening.md) and [room event](dialogue.md#the-choice-in-monikas-room) use `event_instructions` to store one row per command, destination or speech run. The primary key is the ROM file offset. Command operands are integers and speech arguments are individual characters or control symbols. The assembler computes the layout from these records. It checks offsets, sizes, the assembled event digest and both pointer words before replay.

### Validation limits

The glyph table starts with votes from equal-length names, then adds opening anchors, digit codes and inferences supported by multiple distinct strings. Japanese comparisons reuse some training text. Agreement measures consistency. Independent verification requires the font or a rendering trace. Codes 20–23 begin two-byte glyphs, 50 pads fixed slots, 24 marks a newline, 2C a pause, and 4A plus an index inserts a character name. The [dialogue traces](dialogue.md) verify this last command in event 846 and document two additional glyphs, an automatic line wrap and the choice commands in event 401. These interpretations are specific to text context.

The reconstruction re-encodes fixed slots, variable text, cumulative offsets, candidate event spans and all of events `846` and `401`. Unknown glyphs survive as byte escapes. The event spans are located by searching for their encoded bytes, so their equality alone cannot validate the parser. Overlaps count once. Other ROM bytes are copied. No English text is inserted.

### Feasibility checks

The [assessment](feasibility.md) keeps the original search status and flags separate. A `unique_candidate` means one matching byte location and one grouped source sequence. `reference_token` marks a numeric @ token in place of English prose. `japanese_in_english` marks kana or ideographs in the English field. `overlap` marks both owners of intersecting unique spans. The builder preserves candidate offsets and all flags even when the report assigns the row to one primary review group. These tests leave unresolved matches available for inspection.

### Reviewing the local database

Open `sqlite3 -readonly work/rs3.sqlite` from the project root. These queries show matches by event, source conflicts and business candidates.

```sql
SELECT printf('%03X',event_id), printf('%06X',offset), line, neighbors, flags, ja, en
FROM event_review WHERE event_id=0x846 ORDER BY offset;

SELECT slot, decoded, archive_ja, unity_ja, archive_en, unity_en
FROM slots WHERE category='items' AND status!='consistent';

SELECT d.slot, printf('%06X',d.offset), d.decoded, s.category, s.id, s.en
FROM descriptions d JOIN description_matches m USING(section,slot)
JOIN strings s USING(category,id)
WHERE d.section='business' AND d.status='candidate' ORDER BY d.slot LIMIT 10;
```

The event_review view counts ordered, nonoverlapping neighbors within 100 script rows under the same nonempty label and SFC event. It retains repeated hits and does not decide which branch runs. The differences table reports changed banks, byte counts and the first and last changes in each fan reference.
