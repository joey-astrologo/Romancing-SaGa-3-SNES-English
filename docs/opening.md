# Rebuilding Julian’s opening

Event `846` is the first complete event we can read, reconstruct and play from the private database. The Japanese Rev 1 event occupies **459 bytes**. Its 103 commands take 321 bytes. The other 138 bytes form seven speech records, including line breaks, a name substitution and pauses. Each record has an offset, size, operation and decoded arguments in `event_instructions`. There are no unparsed spans inside this event.

## Reproduce it

```sh
python3 -m tools.build
python3 -m tools.review --event 846 --instructions
python3 -m tools.regression --dialogue --jobs 3
```

The review listing prints file offsets and numeric operands in hexadecimal. Sizes and remaster line numbers are decimal. For the annotated gallery, include `--battle` and follow the [gallery instructions](regression.md#local-gallery). Inspect `mesen-julian/trace.tsv` and `results.json` in the reported run directory.

The [reader and writer](../tools/opening.py) cover the command forms used here. The reader uses the two cumulative pointer words in bank FC, then walks the event in order. Opcode definitions determine record sizes. It reads the byte count inside each `48` instruction, handles the second dispatch table after `4F`, and groups text through its explicit pause. The writer derives the fill count from the decoded operands and encodes Japanese glyphs using the reverse mapping. Unknown opcodes, unmapped symbols, incomplete records, a changed name argument or skip, and a wrong final transfer fail the build.

The reader determines speech boundaries before comparing each passage with the matching remaster Japanese. Four of the opening passages also helped establish the character mapping. The live dispatch checks and the original Japanese screenshot references provide separate evidence for their boundaries and presentation.

## File and command checks

| File location | Check |
|---|---|
| `3C008A` and `3C008C` | Little-endian words `0B99` and `0D64`, relative to `3C0800`, give the inclusive start `3C1399` and exclusive end `3C1564`. The first word is also the end of `845`. |
| `3C1399–3C13C0` | Four party checks. Each tests a flag, then either dispatches `4E 05` or proceeds to a byte write and join call. |
| `3C13C1–3C13DE` | Add Khalid and Monika, set the formation, write six positions and switch maps. |
| `3C13DF–3C142F` | Place the characters, fade in, move them, wait and open Julian’s window. |
| `3C1430–3C155D` | Dialogue interleaved with actions, a flash, a sound, window placement and tails. In particular `41 01 48 00` stores the word `0048` at work index 1. The value `48` here is an operand. |
| `3C155E–3C1563` | Close the window, fade out and issue `32 08 48`. The event destination uses big-endian order. The selector receives `848` at CPU address `FC:1562`. |

The assembler checks the original size and rebuilds both boundary words for the emulator. It reads the saved instructions and glyphs back from SQLite and constructs a separate image from the assembled event, the two words and the rest of the supplied ROM. Both the event digest and the entire image must match before any Japanese session starts. Temporary test ROMs stay inside the isolated emulator directories. The supplied fan references are tested separately.

Event SHA-256 is `8bc4faab4ae5d9678d75700edb9ad48cd72cabab75c7c079417a3ecf83a6a832`.

## What the replay checks

The Mesen hook at `C0:1BC6` logs the actual bank, script address and byte at each interpreter dispatch. For action calls it also records the live arguments from `7E:EF00`. The checker follows the decoded path for each protagonist, reconstructs the work buffer including fields retained from earlier commands, and compares every dispatch in order. It checks the party flags at `7E:F482–F483` and formation at `7E:F322–F328` before the map transition.

| Protagonist | Actor ID | Flag bytes after setup | Party members added, in order |
|---|---|---|---|
| Julian | 00 | CA AA | 01 02 03 04 06 |
| Thomas | 03 | AA AC | 00 01 02 04 06 |
| Sarah | 02 | AA CA | 00 01 03 04 06 |
| Ellen | 01 | AC AA | 00 02 03 04 06 |

The player is already in the party. Each route skips adding that actor twice. The standard opening checks reach all 110 records when combined. The short boots for Thomas, Sarah and Ellen stop at the map transition. The longer [tavern replays](tavern.md) check the rest of the scene on all four routes. Record coverage counts the first dispatch of each speech run once. Individual glyph and command reads are checked separately.

| Remaster line | SFC file offset | Bytes | What to look for |
|---:|---|---:|---|
| 59172 | `3C1430` | 17 | Julian reports that the patrol is clear. |
| 59200 | `3C1484` | 24 | Ellen comments on the thunder. |
| 59209 | `3C14A7` | 25 | Sarah asks about monsters. |
| 59222 | `3C14DA` | 31 | Thomas explains their fear of lightning. |
| 59231 | `3C1509` | 10 | Ellen uses Sarah’s name. |
| 59246 | `3C152D` | 11 | One shared laughter window has three tails. |
| 59256 | `3C154A` | 20 | Julian suggests heading indoors. |

At `FC:1509`, `4A 02` temporarily transfers the text reader to `7E:D56D`. The default name contributes two bytes. The custom name in the renamed Sarah replay contributes eight. Both paths resume at `FC:150B`. The checks also require the final event selection and the new `848` range at `FC:1836–1866`. The [dialogue notes](dialogue.md) describe how the game chooses the name source.

## Limits

The byte-identical rebuild stays at its original address and retains its exact Japanese length. External movement scripts and engine routines still come from the original game. The rebuild demonstrates preservation of the instructions that invoke them. The [room choice in `401`](dialogue.md#the-choice-in-monikas-room) adds two different destination formats. A [separate relocation trial](relocation.md) moves that room event across banks. The [English cartridge test](english-cartridge.md) covers the room choice. The [English opening study](opening-layout.md) measures the seven windows and previews possible pages in Mesen memory. The [opening relocation trial](opening-relocation.md) runs the unchanged Japanese script at `FC:E060` and exercises both neighbors. The [first English line](first-line.md) now runs on a separate temporary cartridge. The [storm trial](storm.md) adds both English pages of the second speech. The [name trial](name-window.md) adds the fifth speech and retains the player’s name. The [upper window trial](upper.md) adds Sarah’s question and Thomas’s reply. The [complete opening](finale.md) adds laughter and rain and checks all seven speeches on [four emulators](opening-cores.md). A general event reader remains open.
