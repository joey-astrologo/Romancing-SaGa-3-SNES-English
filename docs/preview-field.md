# Field preview

[Play the ROM](../build/latest-build/RS3-English-Field.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Field.ips) · [Browse screenshots](../work/field-preview.html) · [Verification report](../work/field3/results.json)

Open **RS3-English-Field.sfc** directly or apply the IPS once to a clean, headerless Japanese Rev 1 image. Use a separate save directory. Earlier versions can display English custom names incorrectly. [Roster](preview-roster.md) and the earlier builds remain available.

## Where to look

- Choose Katarina, the last woman. Open the party menu with **Select**. All eight commands and the three summary headings now use the same Bold shapes as dialogue. Equipment opens the character selector. Choose Katarina to inspect **Arms** and **Armor**.
- In Julian’s opening, open the menu after the first forest battle. His six-person party uses **Desert Lance**. Go to **Skills** and select Khalid. The ten categories and actions fit in 64 pixels each. **Forget** changes the equipped skill list when confirmed. Use B to cancel if you want to keep it.
- Continue through Garuda or begin as Mikhail to see **Halt!** and the Tornado question in the same window. The reply appears while the question is still visible.

This is a partial translation. The formation name appears in English in the field summary. The formation selection screen remains untranslated. Locations other than Loanne Palace, character stats and many other menu entries still need work. The Japanese location shown for the forest in the gallery is expected.

## Field menu

The [menu builder](../tools/field_menu.py) keeps the global Japanese glyphs. It draws a local set of 44 cells into VRAM bytes 2500–2FFF. The row list at D7:F510 points the existing menu renderer to those cells. The game’s own flag still blanks the Save row and shortens the cursor cycle. The formation and place values, punctuation, figures, currency symbol and portraits retain their own fields.

The seven matched commands use Steam system entries 391–397 in SFC order. Events translates イベント directly. The summary uses Formation, Location and Funds. The [formation reader](../asm/field_menu.asm) uses the selected record’s original byte offset. Of 32 records, 22 match remaster entries and four more are exact copies of Free For All. Six unreferenced records retain the Japanese reader. No party or save data is rewritten.

[Equipment](gear-labels.md) adds Arms, Armor and Remove. The hand cursor briefly covers the bottom three ink pixels of the final r in Armor on one replacement screen. [Skills](tech-categories.md) uses the remaster terms with the repeated word Skill omitted. The category and equipment graphics load together only for the party menu.

## Timing and dialogue

An early version ran the new equipment reader during character creation. It delayed the tavern transition by one frame on Snes9x. Checking the menu mode inside that reader fixed the tavern but changed which encounters occurred in the forest. The combined version now checks mode at C5:3411 before the second character sheet. The character setup path reuses the source bank and zero destination from the first sheet, reads the first source byte and reaches the original call at C5:341E. The party path branches to C5:29E0. The ordinary opening comparison still rejects execution of the added menu routines during character setup.

On the separate Snes9x test that enters ABC for Julian, the first wolf encounter begins later than in Roster. The replay keeps the original checkpoints at 10,160 and 10,250 and continues to 10,500 and 10,600. It checks the four full screens and all 132 foreground pixels plus the outline on [Julian’s turn](../work/field3/live-field/player.png). The tested default-name routes to the camp retain their original map and movement timing. Encounter timing across arbitrary saves, inputs and emulators remains open.

The [camp challenge](camp-next.md) adds two passages, bringing the 52 relocated scripts to 103 translated passages beyond the four-event pilot. The first pause remains in place. The question needs one more draw, so a button tap confined to the first frame of the original wait could behave differently. The tested inputs resume on the same frame.

Moving Robin’s script and extending the marker lookup leaves **4,384 bytes** for scripts in seven separate spans. One continuous script must fit within a single span. The passive Roster check observed no reads or execution in the new space across 31,440 assisted frames. Other routes and physical hardware remain untested.

## Verification

- The [field checks](../tools/field_check.py) cover 54 screen pairs. A controller route cycles through all eight commands, wraps in both directions and closes the menu. A checkpoint sets the save restriction to verify all seven available entries. The remaining 32 pairs substitute one formation number at a time. All are display tests. They do not establish which parties can obtain each formation.
- The equipment test removes the Silk Shirt and verifies that one copy returns to the bag. The Skills test cancels Forget, then confirms it for Artful Slash. Eight equipment pairs and 17 Skills pairs cover these changes. The checks account for the animated portraits, cursor and the small wall light after returning to the room.
- The three-core suite covers nine writes, 27 reloads and 171 screens across Japanese Rev 1, Roster and Field. Additional cases check English and Japanese custom names, overwrite behavior and six restarts with three files.
- The opening and dialogue suite checks nine Mesen opening pairs, 36 libretro comparisons, 49 scripted routes, 3,072 event lookups and all 1,215 English markers. The initial run reused unchanged pilot and Japanese control recordings. The Field runs are fresh. The longer camp comparison includes four controller routes, 71,020 frame samples, three assisted name cases and 21 pages of the relocated Robin script.

[Run the checks](regression.md#field-preview) · [Project plan](../PLAN.md)

| File | SHA-256 |
| --- | --- |
| ROM | `2c6b9b92369502b8ffd831bc6729a76d4cbac1d607b4dd4d3e086a1fbecedc25` |
| IPS | `61389e82adf3a85806b43bd46b307e4ac1d5b84bda34ce9f9a0aa260a4f93c09` |
