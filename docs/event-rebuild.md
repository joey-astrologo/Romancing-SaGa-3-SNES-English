# Rebuilding the Japanese script

[Extractor and writer](../tools/event_rebuild.py) · [Tests](../tests/test_event_rebuild.py) · [Private results](../work/japanese-rebuild/results.json)

Run `python3 -B -m tools.event_rebuild` with the headerless Japanese Rev 1 ROM. The writer reloads the JSON records from disk, serializes each instruction and rebuilds all 3,072 cumulative end offsets from the new lengths. It compares all 4,194,304 bytes against the input and extracts the records again. The second pass detects semantic metadata changes even when a call and a branch would encode as the same two bytes. Everything outside the tables and event bodies is retained from the source. No playable ROM is exported by this command.

| Bank | Entries | Script bytes |
| --- | ---: | ---: |
| FA | 1,024 | 20,439 |
| FB | 1,024 | 63,481 |
| FC | 1,024 | 55,337 |

## Interpreting the evidence

There are 347 empty entries. The ordinary window reader decodes 2,545 nonempty records and preserves the other 180 as raw bytes. The initial extended archive in Alder reached 2,707 structured entries and 18 held records. Each held entry has an explicit reason and retains its exact source bytes. Even a one-bit change in such an entry fails the rebuild. This is a preservation test. Only the separate [English coverage report](../work/alder-script.html) counts translated passages.

The [additional widths](../tools/event_widths.py) pin the interpreter dispatch bytes. For 0F, C0:1BC6 loads a pair and the low-pair path advances twice. For 3D, C0:337B reads a big-endian address, loads the byte in bank 7E and uses the substitution machinery. For 47, C0:3047 uses the value already present and jumps to the single-byte advance. The [extended selectors](event-extended.md) add fourteen more forms. The ordinary window simulator rejects the archive-only opcode table.

[Menu context](event-menu-context.md) establishes inherited choices, shared helpers and rows that can return to a caller. Gate-only alternatives are marked as transfers when the other incoming edges exclude ordinary execution. Entries 916, 93B and 93C retain a warning that only local rows were counted. No additional execution or relocation is authorized by the archive.

## Hazel archive

The [latest results](../work/japanese-rebuild/results.json) cover **2,725 nonempty records, 89,126 instructions and 139,257 script bytes**. No raw fallback remains in the extended archive. The conservative window reader remains separate. All 347 empty entries retain their exact pointers.

- [Conditional rows](event-rows.md) and [menu playback](event-tail.md) distinguish fixed counts, upper bounds and carried selections. The 16 [Japanese traces](../work/event-tail/results.json) include all nine selections in 4F6 and all three in 684. Entry 684 has a three-row menu, but only the first two indices can reach its second table. The full archive replaces the earlier local-only counts for 916, 93B and 93C with limits of seven, six and six.
- The [overlap reader](../tools/event_overlaps.py) preserves the primary instruction bytes once and stores alternate interpretations separately. In 08C the flag alternatives can select a CC glyph or event 0ED inside another operation. In 414 two item grants can select the embedded 0301 destination. Another path reads a 3C window record before rejoining the primary stream. The flag and grant handlers at C0:2F5F and C0:2E1F have independent code guards.
- The last flag comparisons in 51F and BAC can calculate cursors exactly at the end of 51F and one byte beyond the end of BAC respectively. These are recorded as external edges. Whether those paths run in ordinary play is unverified.
- **A77 and A8F remain unsafe to edit.** Six aligned entries in each have the same physical layout for one through six choices. A synthetic seventh row selects a byte inside a 33 comparison. That byte can be read as glyph 55 followed by a call. The linear form uses that same pair as a branch. Both readings are preserved with a null runtime limit. The forced test does not establish a seven-choice menu in ordinary play.

Run `python3 -B -m unittest discover -s tests -p 'test_event*.py' -v` to check the archive and its guards. Changing an alternate edge, dropping a row limit or replacing a transfer with a same-byte call fails the metadata comparison. The interpreter and the playable preview do not consume the archive-only forms.
