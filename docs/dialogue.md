# Dialogue evidence for Japanese Rev 1

Run `python3 -m tools.build` followed by `python3 -m tools.regression --dialogue --jobs 3`. For each scenario, inspect `trace.tsv` and the named PNGs under the printed run directory. The [Lua driver](../tests/mesen/opening.lua) records live game reads. The [checker](../tools/dialogue.py) compares those reads with the expected addresses, event sequence, state and database spans. The [reference file](../tests/mesen/dialogue.json) holds reviewed RGB digests.

ROM offsets below use the unheadered image. CPU bus addresses include the bank. Script lines are one-based. The runner always verifies the original ROM hash. Ten scenarios use controller input after initializing memory at reset. Three townsman cases set up an isolated event in work RAM. Two additional room cases each change one flag on re-entry. The isolated door case substitutes `402` for `406` at the first interaction. The [relocation trial](relocation.md) repeats the four room cases and the door case on a temporary cartridge.

See [the complete opening reconstruction](opening.md) for all 459 bytes of event `846` and the replay of both name paths from the rebuilt image.

## Reused dialogue

[Six routes through the Sinon tavern](tavern.md) test two different callers of event `84A`, both sources of Ellen’s name, Thomas’s nickname and chosen name, a common reply and two continuations. See the same notes for a case where identical Japanese has two English translations.

## A name that depends on the protagonist

Remaster line 59231 uses `*NPCname $02` in both languages. The SFC instruction at file offset `3C1509` is `4A 02` in event `846`. Ellen is referring to Sarah. The name comes from a different source depending on who the player chose.

| Replay | Protagonist | Source selected by the game | Bytes fetched from the temporary name |
|---|---|---|---:|
| fixed | Julian, slot 00 | Slot 02 in the ROM table at 3D1490 | 2 |
| renamed | Sarah, slot 02 | The name entered on the character creation screen at 7E:F300 | 8 |

The handler at C0:3188 compares the argument with the protagonist ID at 7E:F000. The player path starts at C0:31CB. The other path at C0:3196 indexes eight-byte records at FD:1480. For these examples the game uses one byte per kana, omits padding and runs the expansion as a nested text span at 7E:D56D. Both replays verify the individual reads and return to FC:150B. The longer name fills the entire field. English layout must reserve space for the substituted name and preserve the command even when the English sentence moves it.

## The choice in Monika’s room

Run `python3 -m tools.review --event 401 --instructions` to inspect the full room program. The [reader and writer](../tools/room.py) cover 70 bytes at file offsets `3B08B4–3B08F9`. The two little-endian words at `3B0000` and `3B0002` give offsets `00B4` and `00FA` from `3B0800`. The second address is exclusive. The 24 records include three text runs totaling 33 bytes. The Japanese prompt includes a newline *after* its pause. The first option ends in a newline. The second ends immediately before the input command.

Katarina encounters event `401` twice. The first time, the low nibble of 7E:F4AA is 1. The gate at FB:08B6 transfers to `842` before any of the options are read. After the initial scene, the replay walks down the stairs and exits the room, triggering `400`. It returns through the same door. The room story flag is now 2 and the low nibble of 7E:F485 is C. The checks at FB:08BB and FB:08C2 now allow the prompt.

| File offset | Remaster line | Meaning |
|---|---:|---|
| 3B08CF | 62400 | Prompt with a pause and newline |
| 3B08DE | 62405 | 25 starts the selection |
| 3B08DF and 3B08EA | 62406 and 62408 | 26 starts each option. Text begins one byte later. |
| 3B08F3 | 62409 | 27 waits for input |
| 3B08F4 | 62410 | 2A closes the window |
| 3B08F5 | 62411 | 2F dispatches on the selected index |

The [font measurements](dialogue-font.md) cover the original glyphs, the scroll before selection and an isolated preview of both English rows. The test checks the highlighted row, selection index at 7E:D3BF, option count at 7E:D3C1, script reads, resulting event sequence and final game state. The count goes from 0 before the first option to 1 before the second and 2 when the menu waits for input. The prompt screenshot must fall between the pause and the trailing newline. The options screenshot must fall between the wait and the close.

| Index | Remaster English | Result observed |
|---:|---|---|
| 0 | Wait for the outcome. | The bytes 04 0D lead to event 40D. Its first command sets the story flag to 3. A new scene plays. |
| 1 | Continue preparations. | The interpreter resumes at FB:08F8 with 2E, closes the event and leaves the story flag at 2. Katarina remains in the room. |

At C0:2F5F the flag handler tests a range packed into two nibbles. A miss skips the two-byte destination. A match uses it. At C0:2E73 the menu dispatcher selects a two-byte destination by row. A first byte below 0C starts a big-endian event number. The selector at C0:1B4C sees FB:08B9 for `842` and FB:08F6 for `40D`. The room’s other destinations execute inline. Each `4E 02` skips over a two-byte end slot. The reader preserves both bytes in `2E 2E` even though the return handler at C0:2779 runs only for the first.

| Second visit | Flag 81 | Flag 37 | Last observed action in `401` |
|---|---|---|---|
| Wait | 2 | C | Select `40D` at FB:08F6 |
| Prepare | 2 | C | End at FB:08F8 |
| Isolated actor change | 2 | A | End at FB:08C0 before the second skip |
| Isolated story change | 3 | C | End at FB:08C7 after the first skip |

The two isolated tests change only the low nibble of 7E:F485 or 7E:F4AA at the first gate on re-entry. They verify the original and replacement bytes, both flags at each gate, the actual return address and a closed room screen. Both blocked paths look alike, so the return trace matters. Ordinary controller play covers the first visit and the two menu outcomes.

Interpreting every two-byte destination as an event ID would break this menu. The tests cover confirming either row. Cancelling and selecting other types of menus remain open.

## One townsman in three states

The remaster names this script `phames1`. To test it independently of travel and war progression, the harness uses Katarina’s room as a controlled setting. At C0:1B4C it replaces the requested interaction `406` with `716` in the event selector at 7E:008D. It also sets the low nibble of 7E:F4D9, preserving the upper nibble. Each case starts separately and checks the injected values. The game evaluates the two flag conditions and renders the selected text. This establishes the script behavior. Reaching the speaker in the correct town through normal gameplay still needs testing.

| Scenario | Flag DF | Event containing text | Remaster line | SFC text span, end excluded |
|---|---:|---|---:|---|
| town | 0 | 716 | 63203 | 3BEC73–3BECA0 |
| victory | 1 | 71B | 63261 | 3BED45–3BED68 |
| defeat | 2 | 71C | 63271 | 3BED68–3BED94 |

The victory replay checks both pages around the pause. A single initial glyph fetch repeats when the game opens each window. The trace checker expects that repeat and verifies subsequent glyph boundaries, including two-byte characters.

The rendered lines identify `22 27` as 交 at 3BEC8F and `23 C3` as 抗 at 3BED87. The database records both with evidence `rendered`. The SFC wraps the first line of 63203 without reading a newline command. The second line ends with an explicit 24. Only the matching copy of this one passage drops the first remaster break. Its original cells are retained and the review row carries `sfc_auto_wrap`. Other lines still require their original breaks.
