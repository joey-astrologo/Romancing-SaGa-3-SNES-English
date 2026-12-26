# The Loanne palace kitchen

[Two visits](../work/cress-kitchen/balanced/index.html) · [All eight names](../work/cress-kitchen/balanced/index.html#names) · [Measurements](../work/cress-kitchen/balanced/results.json) · [Borage](borage.md)

Cress adds Steam records 52347 and 52419 in scripts 448 and 44D. The original 39 00 in 448 addresses the first party member. The unique-match list missed this line. The builder encodes both Japanese records and compares the complete native scripts, including the name token and the conditional jumps. It also checks the English against the supplied localization. The trial now has 570 entries in 201 scripts.

## Controller checks

Two power-on runs per build take Julian through his palace interview, across the hall and into the kitchen. He speaks to the person on the right first, then crosses the room to the cook. The same buttons drive both builds. The room checkpoint on each route matches Borage and the approach matches Chicory through frame 135,253.

| Answer | 44D opens | Control returns | 448 opens | Control returns |
| --- | ---: | ---: | ---: | ---: |
| Accept immediately | 136,234 | 136,426 | 136,697 | 136,889 |
| Agree after Monika asks | 136,534 | 136,726 | 136,997 | 137,189 |

The 274,392 frames per build agree on the controller, route, activity, position, random cursor, clock and party. The Japanese game briefly calls a name subroutine in WRAM. English renders the live name within the line. Both conversations close at the same frames with this schedule.

The 64 additional pairs start from the room checkpoint, with a controlled leader and spelling. Each of the eight protagonists has eight cases including the default, the same name typed on the keyboard, one narrow letter and eight W’s. These tests cover the name substitution in isolation. Only Julian has a power-on journey here. The additional 114,752 frames per build include both conversations in every case. Every captured English line matches the Bold font. All final screenshots match the control.

## Renderer and storage

The new FF token within a variable line reads the live leader. A custom name uses the existing keyboard decoder. A default uses the name ID at F000 to select one of eight English spellings. Only the eight protagonists are supported by this token. It is used here in 448, behind the original story checks. The name and punctuation share the same variable-width line.

The first prototype preserved the visible scene but changed the timing of the FE path for earlier edited names. The stack snapshots differed. The revised code preserves the slow-ROM reads and internal cycle through the first letter of FE. All 13 Borage and 16 Chicory checkpoint replays now reproduce the full controller traces, field logs, memory snapshots and screenshots exactly over 142,376 frames.

The new scripts use 53E628–53E6DE and 53CE30–53CE87 including separators. The variable renderer branches at 67A298 into padding at 67A330. The eight names occupy 69A600–69A63F between the previous army text and its table. The selector checks cover 3,072 slots and 229,379 marker results with 39 new text blocks. The original scripts remain intact. The private SHA-256 is `fa5694032422c808ab2f971c014db940fa26418de66ba29efc5dbe4c65dc7131`.

Run `python3 -B -m tools.cress_check` to verify the retained captures and regenerate the report, then `python3 -B -m unittest tests.test_cress` for the negative checks. For a fresh capture with an empty output directory use `tools.cress_run.all_runs()`. The experimental image inherits the provisional Sorrel layouts.
