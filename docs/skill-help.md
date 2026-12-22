# Battle ability descriptions on Japanese Rev 1

## Ellen’s Tomahawk

Run `python3 -m tools.review --skill 56` after rebuilding the private database. The command takes a decimal SFC skill ID. The [Mesen driver](../tests/mesen/opening.lua) plays Julian’s opening from reset, selects Ellen’s Tomahawk in the first fight and opens her techniques after the second fight. The [checker](../tools/ability.py) verifies the combat state, menu reads and database entries. No in-game memory edits or mid-game saves are used in this test.

The Japanese menu describes throwing an axe like a boomerang. The remaster adds range and target information. Its description agrees with the observed SFC action. An English draft for the narrow help box is **Throw your axe at one foe like a boomerang.** Keep the official name **Tomahawk**. Review line breaks and pixel width with the English renderer. The capture shows one axe throw and a single target. This test does not establish every range restriction, the damage formula or a second hit on the return path.

| Checkpoint | Frame | What to inspect |
|---|---:|---|
| Command | 10680 → 10700 | The cursor moves from the hand axe to Tomahawk. WP changes from 0/10 to 1/10 as the displayed cost changes. |
| Target | 10730 → 10750 | The cursor moves from the wolf to the lower fairy. The target byte changes from 80 to 81. |
| Before Ellen acts | 11460 | The wolf now has 54 HP after another action. The fairy still has 88 HP. Ellen has 10 WP. |
| Call and throw | 11485 → 11570 | Ellen calls the move. Her WP drops to 9. The axe crosses the field and the fairy’s HP falls to 7. |
| Damage | 11650 | The screen shows 81. The wolf remains at 54 HP throughout Ellen’s attack. |
| Next turn | 12360 | Tomahawk now shows 1/9. The same hand axe remains available. |
| Technique menu | 16740 | The bottom right shows the original Japanese help in two lines. |

The 81 damage belongs to this particular attack. The numbers in the combat trace use decimal for WP and HP, and hexadecimal for IDs. During this fight, Ellen’s record at 7E:2380 has ID 01. Her queued skill, target, weapon and remaining WP are at 7E:1563, 7E:1560, 7E:1565 and 7E:239A. The two HP words are at 7E:2014 and 7E:2094. These addresses describe this formation and encounter. Check other configurations before generalizing.

## From the menu to the script

The table uses hexadecimal ROM file offsets in a headerless image. The adjacent end pointer is exclusive.

| Source | File offset | Evidence |
|---|---|---|
| Skill name | 3D29F0 | Slot 56 (38 hex) in the ten-byte name table starting at 3D27C0. |
| Help lookup | 3E94FB | The reader at C5:42A1 uses X = 38 hex. The byte at FE:94FB is 27 hex, which selects help slot 39. |
| Start and end | 3D604E and 3D6050 | The two little-endian words are 02E8 and 02FE relative to 3D6200. |
| Help text | 3D64E8–3D64FD | 22 bytes. The first layout pass stops at the full-width space at 3D64F4. The displayed second line begins at 3D64F5. |
| Remaster name and help | Private database | Both language pairs use ID 57 in the skills and skill_help groups. |

Read callbacks also observe a one-byte lookahead beyond each record. That byte belongs to the next record. Never extend a translation into it.

## Coverage and review limits

The 256-byte lookup starts at file offset 3E94C3. In this revision 145 skill IDs point to distinct help records numbered 12 through 156. The remaining 111 bytes are FF. That sentinel means the reader skips this help path. Skills can still have names or descriptions elsewhere. Neither a constant subtraction from the skill ID nor a search for identical Japanese wording is a reliable way to locate these descriptions.

The database stores all 256 entries in `skill_help_map`. The `skill_review` view keeps ROM links separate from the proposed remaster IDs. None of the 145 mapped descriptions had an exact text match in the previous whitespace-only search. All 145 have candidate remaster records. Of these, 143 decoded skill names agree exactly with the Japanese archive. Two need review.

- Skill 110, Sweep, uses a kana spelling on SFC and a kanji spelling in the archive.
- Skill 159, Reverse Slam, decodes with a long vowel mark where the archive has the character for one. Check the displayed glyph before changing the shared decoding table.

Only Tomahawk has been verified end to end. Keep the other 144 as candidates. Inspect alternate gameplay effects, costs, targeting and the original help window for each one.

```sql
SELECT skill, name, help_slot, printf('%06X',help_offset) AS rom,
       description, remaster_id, archive_en, ja, en
FROM skill_review WHERE help_slot IS NOT NULL ORDER BY skill;
```
