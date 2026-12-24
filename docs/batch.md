# Measuring dialogue in batches

Run `python3 -m tools.batch` after the database build. The [dry run](../tools/batch.py) writes [local results](../work/batch.json) and leaves the cartridge alone. Each record includes the Steam line, SFC event, file offset, original size, pilot status, English controls, review issues and any measured rows.

The starting set contains 547 unflagged unique candidates across 182 events with at least one neighboring match. The scanner checks each span against the Rev 1 event boundaries and rejects overlaps. These matches still need instruction decoding. A short match can fall inside another speech, as happened with [Julian’s invitation](tavern.md).

| Reason for review | Passages |
|---|---:|
| One or more missing Bold characters | 0 |
| Choice | 74 |
| Japanese and English Steam pause counts differ | 29 |
| Live name or other directive | 7 |

A passage can have multiple issues. The remaining 437 passages went through word wrapping and the same block encoder as the pilot. Each row’s encoded bytes are decoded back into foreground pixels using the cartridge masks. The tests compare the pixels to the source lettering and check the original 44 widths and masks against the playable build. The analysis uses the [expanded 86-character font](#expanded-bold).

| Assumed window | Fits within the sample | Fits outside the four pilot events |
|---|---:|---:|
| 9 × 3 blocks | 381 | 375 |
| 14 × 4 blocks | 420 | 413 |

Each trial measures the same text independently. It treats each pause as a fresh page, keeps explicit line breaks within a page and normalizes word spacing. A real pause can keep earlier rows visible. The report contains individual row encodings only. It does not insert controls or change the ROM.

## Using the SFC window table

[View the castle comparison and proposed rows](../work/window-review.html) · [Local event report](../work/window-batch.json)

Run `python3 -m tools.window_batch` for the second pass. The [decoder](../tools/windows.py) begins at each original event pointer. It decodes whole commands, validates forward destinations and reassembles the original bytes. Unrecognized commands stop that event. A byte-identical result checks instruction storage. It cannot establish the meaning of every action.

The window records at `FD:EB00` have a 16-byte stride. Bytes 9 and 10 supply the text width and height. The routine at `C0:1340` stores them in the active window’s `D5C0–D5C1` fields. Command `3C` places a window using a template and the top bit selects the slot. Commands `28` and `29` select or open a window. Reselecting a still-open window with a nonzero column starts a new row. Opening a second window can close the first. The detector keeps both outcomes when placement is unknown. A pause leaves the cursor in place. The Japanese renderer advances its horizontal phase by 14 modulo 16. A full English block advances one column.

Most candidates start with four possible size settings and both windows closed. The three menu fragments in `033`, `95F` and `AAE` inherit their windows from known openers. The analyzer also propagates incoming states from known calls and jumps among the candidates until no new states enter the set. This matters because Khalid enters Sinon with a different setting from Julian. The detector keeps both flag outcomes and reports ambiguity when they disagree. The static pass marks cursors affected by live substitutions as uncertain until the window is replaced. In replay tests, the model uses the observed entry setting and follows each character read from RAM.

| Result | Count |
|---|---:|
| Events decoded and modeled | 182 of 182 |
| Modeled events that call other scripts | 78 |
| Passages in modeled events | 547 of 547 |
| One window size and slot across the modeled paths | 443 |
| 9 × 3, 14 × 4, 7 × 1, 6 × 6 and 15 × 12 respectively | 341, 76, 20, 3 and 3 |
| Encoded outside the pilot | 98 passages in 48 events |

Another 101 passages have ambiguous windows and three have no active window on a modeled path. Every event in this sample now rebuilds byte for byte. Individual passages still need review before insertion. Unknown commands, missing targets and recursive call paths stop analysis of the affected event. The sample cannot establish every possible caller in the game. The report lists known links and counts additional open-window entry states per event.

The [compiler](../tools/window_batch.py) accepts isolated text starting at the top left. It retains the original pauses, omits redundant newlines after full rows, uses short skips for spare drawing steps and adjusts relative skip distances. It accepts [longer dialogue](#longer-dialogue) at a single input pause followed by a close. Three reviewed timed windows adjust the wait operand. Choices, names, shared or scrolling text, unreviewed timing changes and branches into a replacement stay on hold. The local report records reasons and includes unplaced copies of eligible events. Pacing, tile use, inherited state and story context still need runtime review for every untested copy.

## Castle replay

Run `python3 -m tools.window_check --jobs 6` with the normal Mesen setup. The [observer](../tests/mesen/windows.lua) samples the active slot, open flag, dimensions, cursor and horizontal phase at each interpreter dispatch and on both sides of glyph drawing. Ten Japanese sessions cover the four pilot events, the castle opening and three NPC events. Across those sessions, the model checked 5,198 dispatches, 3,264 glyph draws, 158 pauses, 43 automatic wraps, 86 scrolls and three first-character retries. The counts include repeated scenes across routes.

Two more sessions use a temporary copy of event `840` at `FC:E060` with Steam line 58427 in English. The three rows measure 136, 91 and 98 pixels. Nine blocks fill the first row, the second ends with a newline, and a short skip accounts for one remaining frame. All 359 dispatch times per route agree with the Japanese run. The wait, pause and close keep the original cursor. The final horizontal phase differs until the next window opens. Katarina and Monika both enter `841` at frame 3474. The [checker](../tools/window_check.py) compares the surrounding commands, all 108 English tiles, reviewed screenshot masks and subsequent route traces.

## Linked events

[View the six screenshots](../work/linked-review.html) · [Replay checker](../tools/linked_check.py) · [Mesen observer](../tests/mesen/linked.lua)

Run `python3 -m tools.linked_check --jobs 4` after the database build. Each run uses a fresh copy of Rev 1 or the temporary crew cartridge. The castle trial and crew trial together exercise three of the 41 proposed replacements in English. Both leave the four-event pilot unchanged.

**Normal room route.** All four runs check both window slots during 528 dispatches. In event `842`, selecting the second window at `FC:10E4` closes the first. Returning to it at `FC:1110` starts a fresh window. Later, the jump from `842` through `B48` to `B3A` carries the same 7 × 1 window in slot one across frames 7659–7661. The cursor stays at column three, row zero, with phase ten.

**Nested call.** At the room interaction, the fixture substitutes event `4E3` for `406` and sets the low nibble of `F4BE` to zero or three. The game opens a 9 × 3 window and calls `4E5`. The first path draws the polite Grail question there. The other jumps to `4E4` for the casual version. Both return to the pause at `FB:50B0`. The first cursor ends on row three at column seven with phase two, the second at column five with phase six. Column and phase values are the raw interpreter counters.

A low event pair at a dispatch boundary saves the three-byte return address and two-byte limit. A destination in a flag or choice table and a `32` jump replace the current script. Neither restores the window. At `C0:3756` a return restores the script bounds while `D51B` still identifies the last selected event. The original trial font checked that ID. The [new renderer](#english-after-a-call) uses the restored script address for the affected lines.

**Crew conversation.** The other pair of runs substitutes `4B3` and leaves the flags alone. The trial relocates 33 bytes at `FB:40D0` to an 86-byte copy at `FC:E060`. Steam lines 48149 and 48156 measure 76 and 86 pixels in Bold. The question opens a framed window implicitly. The answer uses explicit placement and a transparent background. Seven skips in the question and one in the answer keep all 28 dispatch frames aligned with Japanese. Both runs pause on frames 7876 and 8055, close the windows on 8032 and 8142 and finish on 8157. The checker compares 108 tiles per English screen, including the unused space.

The room fixture tests the actual scripts under controlled conditions. Travel, quest flags, positioning in the original locations and other emulators still need separate checks. The Grail tests end at the first returned pause.

## Inline branches

[View eight Mesen captures](../work/branch-review.html) · [Branch checker](../tools/branch_check.py) · [Regression tests](../tests/test_branches.py)

The original branch failures covered 44 events containing 141 candidate passages. All 44 now decode and reassemble. Support for additional command lengths and substitutions also resolves 23 other events. At that stage the 15 earlier event copies remained byte-identical and the compiler added three unplaced copies for `4DD`, `75D` and `B59`. Of the 383 passages with a known size and slot, 133 use characters outside the 44-character pilot alphabet. Some have additional review issues.

At `C0:2E73`, command `2F` indexes the chosen row in steps of two bytes. At `C0:2F5F`, command `33` compares the flag to an inclusive range and selects either the next byte or the byte two places later. A selected byte below `0C` starts a big-endian event ID. Otherwise the interpreter continues reading instructions there. The first two bytes can hold a glyph and a return. A final option can start a longer command. An ID reached by falling through ordinary instructions can still be a call.

The assembler preserves every fixed entry offset and checks that the entry still begins on an instruction boundary. It rejects a replacement that changes an inline entry into an event ID. Only the explicit distance in `4E` can be adjusted. Item names and money drawn from RAM leave the cursor uncertain.

Run `python3 -m tools.branch_check --jobs 6`. The fixture triggers two events from the room interaction in Mesen. The six sessions cover representative paths. The other newly decoded events still need individual review.

**Changing a word inside a sentence.** In Japanese event `01E`, the fixture sets the low nibble of `F4BE` immediately before the call to `B75`. Value six takes the inline `EF 2E` path, printing 私 and returning on the next dispatch to `FA:0E9F` at frame 8166. Value five follows the second test and a forward skip, printing あたし and resuming at frame 8170. The same window continues at column five or seven. Both runs stop at the next pause.

**Turning down an offer.** A second pair of routes compares Japanese event `045` with a temporary copy relocated from `FA:197E` to `FC:E060`. Only Steam line 73950 is in English. This isolated test adds Bold digits 0 and 2 after the pilot’s 44 characters. The two rows occupy four and seven blocks. A newline and two skips keep the original 14 print dispatches. The menu remains in Japanese and the automatic batch still holds choice events for review.

| Input | Observed result in both versions |
|---|---|
| Accept the first offer | Enter `046` on frame 8267 with 1,000 in `EF01` |
| Refuse the first offer | Continue inline and pause at the 2,000-aurum offer on frame 8284 |
| Accept the counteroffer | Enter `046` on frame 8587 with 2,000 in `EF01` |

The checks stop shortly after the transfer. They establish the amount passed to the next event. The eventual inventory change and the natural quest route remain untested. No temporary cartridge is exported.

## Expanded Bold

[View the six captures and browse company names](../work/alphabet-review.html) · [Font data](../tools/lettering.py) · [Replay checker](../tools/alphabet_check.py)

The new batch font uses 86 of the 128 available slots. Its first 44 widths and masks match the pilot byte for byte. The next two match the 0 and 2 from the counteroffer test. It includes both cases of the Latin alphabet, all ten digits, accented letters and punctuation. Each digit advances seven pixels. The whole table needs 86 width bytes and 5,504 mask bytes. Coverage applies to the 547 matched passages. Other remaster text, including unresolved references and Japanese strings, still needs review.

The pilot lacked at least one glyph in 193 passages, including 133 with a known window size and slot. The expanded font removes all 193 glyph warnings. The number eligible for dry-run layout rises from 282 to 437. The window compiler adds 13 replacements to the original 28 and preserves their encoded text. At that point the 41 proposals covered 23 events outside the pilot. The next experiment addressed 19 more passages after calls. Names, choices, timing and shared windows still limit what can be compiled.

Run `python3 -m tools.alphabet_check --jobs 4`. Two temporary copies of event `4B3` display the complete alphabet and example strings in the room fixture. Two more Mesen sessions compare Japanese event `AF3` with an English copy at `FC:E060`. The only translated speech is Steam line 32328 about the Masquerade. It measures 166, 222 and 142 pixels in a 224-pixel window. The first row ends in a line break. The second fills all 14 blocks, so the engine wraps automatically. Two skips preserve the dispatch count.

Both versions reach the wait on frame 8290, close the window on 8485 and reach the final return on 9545. The trial verifies the neighboring Japanese screens and the two name substitutions. It uses Katarina’s room to trigger the event, so reaching the scene through the quest and checking it on hardware remain open. The [business measurements](business.md#english-spacing) use the same glyph widths without the dialogue outline. The playable build still uses the original 44 characters.

## English after a call

[View the comparisons](../work/return-review.html) · [Replay checker](../tools/return_check.py) · [Font hook](../asm/room.asm)

Run `python3 -m tools.return_check --jobs 6`. The compiler marks passages that may follow a call with `after_call`. The 19 eligible passages are distributed among 12 events. Each trial uses the same free space at `FC:E060` on its own copy of Japanese Rev 1. All 23 earlier event copies remain unchanged. That brought the total to 60 proposals across 35 events outside the pilot. They still need placement together and review in context.

The new hook checks the script bank, its ending address and the marker before reading a sorted table immediately after the relocated script. Each four-byte entry contains the two 16-bit bounds of one English interval. The interpreter has already fetched the marker, so both bounds advance by one. The upper bound is exclusive. This keeps intervening Japanese text and names in bank `7E` on the original glyph path even when `D51B` still identifies a different event. A shared boundary also matters in the replay checker. `FB:511F` ends `4E3` and starts `4E4`. The active limit distinguishes the two.

| Script | English checked in Mesen | Result in both languages |
|---|---|---|
| `4E3` through `4E5` | 46173, “Bwa-ha-ha-ha!” | Pause on frame 8424, finish on 8458 |
| `4E3` through `4E5` and `4E4` | Same laugh after the alternate question | Pause on frame 8424, finish on 8458 |
| `631` after two calls to `B4C` | 79321, “R-Robin!” and 79348, “How can we ever repay you?” | Pauses on 8169 and 8824, three unchanged Japanese pages in between, finish on 9398 |
| `AF3` as a separate control | 32328, the Masquerade speech | All eight glyphs from two live names use the stock renderer, final return on 9545 |

The fixture starts these scripts in Katarina’s room. The lower Robin window extends below the viewport in both versions. The gallery shows the captured frames and decodes the complete text tile patterns from video memory with a neutral backdrop. This verifies the lettering. Positioning in the original scene remains open. Three of the 19 newly compiled passages have run in Mesen. The other 16 have assembly and dispatch checks only. The playable pilot and IPS still use the previous renderer.

## Voices in the dark

[Compare all five passages](../work/rescue-review.html) · [Replay checker](../tools/rescue_check.py) · [Regression coverage](regression.md#voices-in-the-dark)

Events `4AB` and `4AC` contain 17 sampled passages. The decoder now resolves all 17 window sizes. Five passages have their own windows and enough time for English. Nine share a window or exit, one has a different pause layout, one continues from an earlier row and one needs source review. The trial uses the original dark background. Japanese text beside a translated speech comes from other windows.

| Event | Steam line | English | Window | Captured frame |
|---|---:|---|---|---:|
| `4AB` | 47547 | Over here! Follow my voice! | 9 × 3 | 8913 |
| `4AB` | 47564 | Ouch! | 7 × 1 | 9082 |
| `4AC` | 47883 | Is that so? | 9 × 3 | 12067 |
| `4AC` | 47909 | Thank you. I was a bit...unnerved. | 9 × 3 | 12616 |
| `4AC` | 47961 | Fear not—help is on the way! | 9 × 3 | 13538 |

**Screen transition.** The extended interpreter dispatches `4F4B` to `C0:24D6`. The handler increments `D6B8` and `D006`, calls `C0:094D`, clears `D6B8` and advances through `C0:1C7A`. It takes no operands. The next instruction is a separate `32` jump. In both paths the display routine takes 32 frames and the jump follows on the next frame. The active window keeps its size, open state, cursor and phase through the handler. One path has an open window at this point and the other has both windows closed.

**Indirect glyph.** The nested call from `4AB` to `4B0` can transfer to `4B1`. Its first instruction, `4F 2A 00 F3`, takes a little-endian WRAM address. The reader at `C0:327F` checks the first byte there. Values `00` and `50` skip the draw. The observed codes `87` and `20 DD` each dispatch one glyph via `7E:D56D`. The script resumes four bytes after the instruction began. The compiler treats that cursor as uncertain. Event `48F` now decodes too, but the inherited window size is ambiguous.

**Replays.** Run `python3 -m tools.rescue_check --jobs 6`. The room interaction starts `4AB` in every rescue run. One pair sets flag `36` to C during the test in `4B0` to exercise the indirect read. The other supplies a party count of three for the comparison that selects `4AC`. The fixture restores the value at event selection. The first pair enters `4AD` on frame 12687 and the second enters `4AE` on frame 13963. Each English run replaces one script on a separate temporary cartridge. The quest route, the following events and a combined translation still need testing.

## Items and equipment

[Compare the Eraticator reply](../work/party-review.html) · [Replay checker](../tools/party_check.py) · [Mesen setup](../tests/mesen/party.lua)

The four events contain 12 sampled passages. Steam line 82273 passes the existing checks. Four others have ambiguous windows, three continue from an earlier or variable cursor, two share a window or exit, one needs source review and one belongs to a choice event. The compiler leaves those 11 passages in Japanese.

**Inventory check.** Command `4F0F` takes an item ID. At `C0:2B89`, the game checks up to 32 inventory entries and then eight equipment slots per party member. A match selects the first two-byte slot after the operand. A miss selects the next slot. At `C0:2B6C` the interpreter can select another event or continue inline. Neither path consumes the item.

| Event | Test input | Observed path |
|---|---|---|
| `0A4` | Everfrost Crystal (`07`) in the last equipment slot | Execute the skip at `FA:323A` and reach the request at `FA:324B` |
| `0A4` | No crystal | Close the window at `FA:323C` |
| `5C5` | Eraticator (`F0`) in the bag | Return early and finish on frame 8036 with one copy |
| `5C5` | No Eraticator, story flags set for the reward | Continue at `FB:95B7` in the original and finish on frame 9526 with one copy |

The translated reply “This should do the trick.” appears after a call to `BC7`. It uses 130 of 144 pixels. Nine blocks and one skip preserve the original ten dispatches. Both versions pause on frame 8456, draw the same surrounding Japanese pages and run the grant command on frame 9365. The already-owned route bypasses the translated passage. The crystal test stops before choosing a response.

**Equipment transfer.** Command `4F51` takes a party member ID and continues three bytes after the command began. The handler at `C0:2C9F` searches the party and tries to put each equipped item back in the bag. In `756`, the fixture supplies member `09` with two crystals. Their inventory stack grows from two to four. A Greatsword fills an empty slot. In the full-bag run two Greatswords go to storage, where the count rises from 98 to the cap of 99. All eight equipment slots end empty in both runs. In the other scene, `A20` reaches `A21` on frame 10609. With member `09` absent, the transfer leaves the observed equipment, inventory and storage unchanged.

These runs start scripts from the room interaction with controlled flags. Each reward run uses either Japanese Rev 1 or a temporary cartridge replacing only `5C5`. The five other controls use Japanese Rev 1.

## Dialogue choices

[Compare battle and training selections](../work/menu-review.html) · [Replay instructions](regression.md#dialogue-choices)

Six more events rebuild byte for byte. Twelve of their 14 sampled passages have a single window size and slot. Both passages in `528` still have multiple possibilities. The general compiler holds all 14 for review. The two English trials below use four sampled matches plus four adjacent rows verified against the Japanese script.

| Event | What Mesen showed |
|---|---|
| `033` | `032` opens the menu. The three selections lead to `034`, `035` or the inline command at `FA:14CA`. |
| `447` | All three selections at `31` close both windows and continue with the same reply at `FB:1D87`. |
| `478` | The first menu queues `479` or `47A`. Both return to `FB:297D`. Both tests choose the second row of the next menu. |
| `528` | One row queues `529` with `FB:6412` saved for return. The other queues `4D4D` and resumes there immediately. The first run stops during `529`. |
| `95F` | `AAC` opens the menu and calls `95F`. After the four rows, control returns to `AAC` for selection at `FC:A5DD`. |
| `AAE` | `AAC` transfers to `AAE`, which draws the rows and handles the choice at `FC:A67F`. |

Command `2F` indexes destinations in the current script. Command `30` at `C0:2EA3` queues one two-byte action and advances past **all** pairs. The decoder follows each supported call and combines the returning window states with any path that skips the call. It accepts the observed `4D4D` pair and rejects unknown action types.

The battle and training trials use Steam lines 55976–55982 and 18821–18827 respectively, taking every second line. Both preserve all four row markers, three line breaks and the original 9, 9, 9 and 11 drawing steps. The English labels begin 48 pixels into the 224-pixel window. The widest, “Commence Battle”, takes 92 of the remaining 176 pixels in Bold. The room fixture checks the menu and first command after each selection. Playing through the original battles and training remains open.

## The Tornado

[See both replies in Mesen](../work/tornado-review.html) · [Replay instructions](regression.md#the-tornado)

Events `852`, `853` and `858` rebuild byte for byte. Their ten sampled passages have nine 9 × 3 windows and one 14 × 4 window. Two isolated replies in `852` fit their original timing and can be compiled automatically. The other eight involve an existing cursor, a shared window, a pause difference, extra drawing steps or a source review. All 38 previous event copies are unchanged.

| Steam line | English reply | Row widths | English blocks | Timing skips |
|---|---|---|---:|---:|
| 61063 | I’ve been called that. | 112 px | 7 | 7 |
| 61089 | As long as ya pay me, I’ll go wherever ya want. | 133 and 113 px | 17 | 6 |

The temporary cartridge moves the 850-byte script to `FC:E060` with 962 bytes. The first reply starts at block two of the pattern table. The second starts at block zero and fills the first row, letting the original renderer wrap automatically. The two changed pages are 21 and 25 of 28 through the first supply prompt. Both versions call `853` on frame 13809 and add the same 16 items to the bag. When flag `35` is `C`, both jump to `858` on frame 13684. All 27 pages before the jump retain the same tile patterns as their respective supply routes.

**Clears.** The handler for `4F40` at `C0:1EF5` resets column, row and horizontal phase in the selected slot. It leaves the open flag and dimensions alone. Five of the seven clears in the `852` room replay operate on a closed slot. The clear at `FC:2CC2` in `858` keeps the open 14 × 4 window. The static model ignores stored cursor values while a slot is closed.

**Item grants.** Command `42` reads an item ID from an indexed slot in `EF00` and checks the 32 bag slots. The handler at `C0:2E1F` can select three different entry points. The interpreter checks each selected pair for an event jump. At the last grant in `853` the observed paths are as follows.

| Test condition at `FC:28AC` | Selected address | Next action |
|---|---|---|
| Room inventory | `FC:28AE` | Raise item `06` from two to three and place a window with `3C 00 03 23`. |
| All 32 slots filled with other items | `FC:28B0` | Read `03 23` as a jump to event `323` without pushing a return. |
| Item `06` already at 99 | `FC:28B2` | Skip the window placement and continue with `4F30`. |

The two forced failures leave every inventory byte unchanged. The decoder preserves the shared operand bytes and checks all three fixed distances when assembling English edits. In `859`, forcing item `01` to 99 at `FC:2E06` reaches a newline with no open window. The game advances the stored row, opens a window on the first glyph and retries that glyph. Steam line 61700 now stays under review for a possible closed window. The forced conditions test the interpreter. Their reachability in ordinary play is still unknown.

## The arrest and a changing name

[See the three English lines](../work/extended-review.html) · [Replay instructions](regression.md#the-arrest-and-a-changing-name)

Events `40D`, `412` and `8CF` rebuild byte for byte. All nine sampled passages use 9 × 3 windows. Following `412` into `B59` adds five open-window entry states. Steam line 71575 in `B59` was already held for a continuation and now has more than one possible window. This leaves a net gain of eight resolved sizes. All 39 earlier copies are byte-identical.

| Event | Steam line | English | Row widths | Scope |
|---|---:|---|---|---|
| `40D` | 62742 | Apologies, Milady. | 94 px | Automatic copy |
| `8CF` | 17854 | I caught you, so no running away! | 86 and 88 px | Shared window trial |
| `8CF` | 17868 | I don’t have any. | 89 px | Shared window trial |

**Storage.** The lower reply in `40D` uses six blocks and two timing skips. The upper question remains visible. At frame 11679, command `4F26` at `FB:0C3D` enters `C0:29E4`. It moves occupied bag slots into storage, then checks equipped items against the bit table at `FE:9718`. In the second fixture, equipped items `70` and `71` stay on the character while three copies of `70` in the bag move into storage. Item `14` saturates at 99. Both versions resume at `FB:0C3F` on frame 11680.

**Addition.** Event `412` calls `B59`, where flag `35` set to `C` selects `B60`. At `FC:D41D`, command `4F38` adds the four bytes at `7E:EF01` to the little-endian value at `7E:F31C`. Both cases add 1,000,000. The direct test starts at 65,535 and ends at 1,065,535. The nested case starts at zero and preserves the saved return to `FB:0E28`. The handler resumes at `FC:D41F`.

**Live name.** Both English speeches in `8CF` end at a pause and a speaker switch. They remain outside automatic compilation. The trial breaks the first line after “so” and checks that the game clears and reuses the window before the second reply. The interpreter retains ID `8CF` for the first speech and `8DF` for the second.

Later, `4F2F 00` at `FC:5079` reads a name index from `EF00`. The observed index `21` selects six bytes from the table at `FD:1480`. When the index matches the lead character, the handler reads the name at `7E:F300`. An eight-byte example includes one two-byte character and yields seven glyphs. A leading `50` yields no glyphs. All three cases return from the buffer at `7E:D56D` to `FC:507C`. The names retain the Japanese renderer.

## Bank and ending

[View the bank and optional ending spoilers](../work/bank-review.html) · [Replay instructions](regression.md#bank-and-ending)

Events `8A7` and `B1B` complete the 182-event sample. Their six candidate passages have known dimensions. The bank contains a choice, and the timed ending continues in a window containing a live name. All six stay outside the automatic replacements. The [two temporary trials](../tools/bank_check.py) exercise these layouts separately.

**Withdrawals.** Command `4C` at `FC:453F` compares the 16-bit wallet at `7E:F31A` with the threshold at `7E:EF01`. The script sets the threshold to 10,000. At or above the threshold the next pair selects `8AA`. Below it, the script resumes at `FC:4542`. The menu replaces the overlapping prompt. The Japanese label has three drawing steps. Matching those three frames limits the English label to 48 pixels inside a 144-pixel window. The original trial uses “Yes.” and retains “Withdraw funds?” and “Not right now.” from lines 70516 and 70522. A [separate experiment](../work/withdraw-review.html) fits Steam line 70520, “Withdraw.”, in 52 pixels by adding a fourth draw. The menu opens one frame later. This choice is outside the 29 dialogue passages.

| Input | Wallet and savings before | Wallet and savings after |
|---|---:|---:|
| Withdraw | 1,200 and 70,000 | 10,000 and 61,200 |
| Decline | 1,200 and 70,000 | 1,200 and 70,000 |
| Withdraw all available | 1,200 and 3,456 | 4,656 and 0 |
| Reach the limit exactly | 9,999 and 1 | 10,000 and 0 |
| Already at the limit | 10,000 and 12,345 | 10,000 and 12,345 |
| Empty account | 0 and 0 | 0 and 0 |

The game temporarily adds the wallet to the four-byte savings value at `7E:F31C`. Below 10,000 combined, `8A9` transfers everything to the wallet. Otherwise the game keeps the excess in savings. The six paired results agree with the Japanese game.

**Ending layout.** The final nonempty record at `FD:ED80`, template `28`, defines a transparent 15 × 12 window. Every English row uses at most 14 blocks. Explicit breaks keep all six groups on their original rows and prevent the last line from scrolling. The draft adapts Steam lines 34163, 34168, 34175, 34182, 34189 and 34194 to fit the original timing and the position of the live name. In particular, the final Steam line would take 277 pixels in a 240-pixel window.

The original `39 00` draws the lead character’s Japanese name on row four. In the English draft it follows six blocks of text and starts at horizontal phase 14. With the default name the waits begin on frames 8072, 8228, 8400, 8563, 8728 and 8875. With an eight-character test name the last five waits begin four frames later in both languages. Both versions finish on frame 9166. These checks cover the isolated event. Natural ending routes and the final English wording still need review.

## Longer dialogue

[View the paired screenshots](../work/longer-review.html) · [Replay instructions](regression.md#longer-dialogue)

The original Japanese drawing count measures time. The English layout uses the window dimensions and the widths of the Bold letters. The 29 passages held solely for extra drawing time add 1 to 12 steps each. They cover 21 events, including eight events with no earlier copy. The 69 earlier replacements retain their exact text bytes. Reassembly moves some of their addresses and relinks any affected forward skips. The batch has 28 replacements after script calls, including eight in this group.

For the 26 input pauses the game draws all rows, executes the original `2C` and waits for the player. The recorded controller input reaches every window in time. A player pressing earlier could see a different response while the text is still printing. In Robin's scene, line 79830 has five extra draws and one additional frame between draws at 8888. Both versions close at 8982.

The other three windows use `2B 20` followed by `2A`. Each wait unit lasts two frames. The compiler checks the wait address, original bytes, additional drawing count and incoming branches before reducing the operand. A one-frame skip rounds the odd count on line 59437 up to six without drawing a tile.

| Event | Steam line | Extra drawing steps | Wait operand in hex | Close frame in both event replays |
|---|---:|---:|---|---:|
| `49F` | 47074 | 2 | `20` → `1F` | 8521 |
| `847` | 59437 | 5 | `20` → `1D` | 10559 |
| `AF5` | 32449 | 12 | `20` → `1A` | 8357 |

All three retain their close times. Review the shorter time with the entire sentence visible, especially the 12-frame reduction in `AF5`. The isolated test checks every English letter, outline and tile. Event replays start from the castle opening or Katarina’s room and may use different scenery or actor positions. On lines 66873, 63460, 60185, 61751 and 61876, the window crosses the screen boundary in both languages. English tile data is complete in video memory. Verify placement on the original maps before release.
