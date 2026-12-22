# Sarah’s name in the fifth opening window

The [opening cartridge](../tools/name_window.py) prints the fifth speech in two English pages. The first page ends with “called”. The second page starts with the name supplied by the game and puts the end of the sentence on the next line. Both pages leave Thomas’s Japanese text in the upper window. The first, second and fifth speeches of [event 846](opening.md) now run in English in Mesen.

## Inspect the cartridge

```sh
python3 -m tools.build
python3 -m tools.regression --name-window --jobs 6
```

Pass the printed directory to `python3 -m tools.gallery` and open `work/screenshots.html`. The first section shows both pages, the default and custom names, the original name screen, the earlier Japanese sentence and the two following windows. The [full suite](regression.md#run-locally) includes the separate English room and save tests. The runner deletes each temporary ROM and keeps screenshots and traces private.

## A live substitution

The Japanese sentence at file offset `3C1509` starts with `4A 02`. The [remaster match](dialogue.md#a-name-that-depends-on-the-protagonist) at line 59231 places the name near the end. In the [layout study](opening-layout.md), Sarah fits on a single page with the rest of the sentence. The eight-character player name needs four rows in a three-row window. A shared page break keeps the name next to the end of the sentence in both cases.

| CPU address | Bytes | What the game does |
|---|---:|---|
| `FC:E268` | 70 | Draw 101- and 114-pixel lines, then pause at `FC:E2AD` |
| `FC:E2AE` | 9 | Close and reopen the lower window at the original position with the original speech tail |
| `FC:E2B7` | 2 | Execute the original `4A 02` instruction |
| `FC:E2B9` | 28 | Start a new line, draw the final 86 pixels of text and pause at `FC:E2D5` |
| `FC:E2D6` | 81 | Close both windows and execute the unchanged rest of the event through the transfer to `848` |

The [original lookup](dialogue.md#a-name-that-depends-on-the-protagonist) uses the character table at `FD:1490` when another protagonist is speaking about Sarah. On Sarah’s route it uses the name at `7E:F300`, even when the player accepted the default. The handler copies the active bytes into `7E:D56D`. During the nested read, the stack depth at `7E:0077` is two. The second entry at `7E:D522` holds the return address `FC:E2B9` and the exclusive script end `E327`.

The [drawing routine](../asm/room.asm) recognizes the exact two-byte default `8C A8` only within that substitution. It checks the event, bank, stack depth, saved return pointer, buffer end and current cursor. Each of the two stock draws copies a 16 × 16 block of the English name from the cartridge. The original renderer applies the background and transfers the tiles. No name bytes or save fields change. Typing exactly the Japanese default has the same display as accepting it.

The long player name starts with the same two bytes and continues through `7E:D574`. It goes through the Japanese font, with no reads of the English name masks. At 14 pixels per character the eight characters occupy seven full blocks. The next line starts at slot 32, leaving slot 31 unused. The two-block default starts its next line at slot 26. Both versions start the second page at slot 24 and draw the suffix at the same screen position. English keyboard input and general English name rendering remain separate work.

## Replay evidence

Each confirmation below is an A press from the replay. The player controls both pauses. The extra page adds 60 frames on this input schedule compared with the [storm cartridge](storm.md).

| Replay | First pause | A | Second pause | A | Event 848 |
|---|---:|---:|---:|---:|---:|
| Julian | 1704 | 1740 | 1760 | 1800 | 1942 |
| Julian with extra time on Ellen’s storm speech | 1764 | 1800 | 1820 | 1860 | 2002 |
| Fixed name, Julian and Sarah tavern routes | 1644 | 1650 | 1670 | 1710 | 1792 |
| Thomas and Ellen tavern routes | 2004 | 2010 | 2030 | 2070 | 2152 |
| Sarah with eight characters | 2004 | 2010 | 2036 | 2070 | 2152 |

The [observer](../tests/mesen/first_line.lua) records the name source, saved cursor, buffer and mask reads in `name.tsv`. It also captures all 108 lower-window tiles on each page. The checker tests the text tile addresses, all patterns including blank areas, both upper-window captures, 62 Latin block draws and the [reviewed screenshot references](../tests/mesen/name-window.json). The first page matches the preview’s white lettering. A blinking arrow appears in the preview’s unused third row. The custom-name page matches all 144 × 48 pixels of the lower preview.

All ten runs compare against the storm build. Eight enter the scene, including four routes into the tavern. The two neighbors through `845` and `847` must have identical traces and no name mask reads. Four additional runs on the clean Japanese game delayed the original storm and name confirmations by 60 frames each. They reproduced every recorded row from `848` onward, excluding the additional selector logging in the test cartridge. Relative to the storm build, Julian and Sarah reached `849` and `84A` 59 frames later. Thomas and Ellen reached them 60 and 59 frames later respectively. All four routes resumed the later tavern dialogue exactly 60 frames later.

Two isolated fault checks used temporary copies. Changing the second byte of the table name to `82` kept both Japanese glyphs and the English continuation. The normal expected-buffer check rejected the substitution. Clearing a foreground bit in the first letter of Sarah failed the first tile comparison. The [unit tests](../tests/test_name_window.py) independently decode both foreground and outline planes.

## Cartridge audit

The event grows by 100 bytes to 711. The selector still starts at file offset `3CE030`, the script at `3CE060`, and 28 character masks at `3CE400`. The 329-byte routine starts at `3A5880`, followed by 28 widths at `3A59E0` and 128 bytes of default-name masks at `3A5A00`. The selector and font hooks stay at `001B86` and `3F1FF7`. The checksum at `00FFDE` is `7367`. Exactly 3,007 bytes differ from Japanese Rev 1. All 3,072 original event ranges and payloads are intact.

Only Mesen has run this opening build. The three-core tests use the separate room cartridge. The [next test](upper.md) adds Sarah’s question and Thomas’s reply, including the upper window that stays open during both name pages.
