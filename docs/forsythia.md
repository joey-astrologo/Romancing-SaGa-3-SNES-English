# Forsythia · Battle Prep

[Comparison and help catalog](../work/forsythia/index.html) · [Verification](../work/forsythia/verified.json) · [Tests](../work/forsythia/tests.log)

Choose Battle Prep when talking to the soldier in Khalid’s camp. This high-resolution screen uses separate readers from the general party menu and the battle command list. The private build covers the banner, prompts, two headings, formation and tactic lists, page graphic and contextual help. The banner composes the role and name at runtime. The focused headings move clear of the arrow. Page numbers and use counters retain their original graphics.

## Sources

System rows 1140–1146 supply the title suffix, two prompts and headings. The eight ranks come from army_roles. The original help directory at FD:B000 has 64 entries before the ranks. IDs 0–2 are prompts, 3–14 are formation help, 15–18 are numbered placeholders and 19–63 are order help. The SFC indexes orders differently from Steam. The reader uses the existing Japanese label crosswalk. Slot 24 uses the description for Steam’s trebuchets. The SFC-only preset and Human Shield wording are on the [editing list](editorial.md).

[Compiler](../tools/tactics.py) and [reader](../asm/tactics.asm) use gaps in bank 4E and keep the original FD text. The original code still sets the selection, counts, ranking statistic and target screen. The first trial revealed title bytes in the second graphics plane. The routine clears its temporary name buffer before the next transfer. Unlocking more choices exposed an additional Japanese Page label. All these labels now use Bold.

## Test scope

The Snes9x replay starts from the soldier menu reached on Heliotrope. The ordinary inputs open both lists, read the first and last tactics and cancel. The assisted swap unlocks extra pages, equips Full Force and Bottom Attack, and returns to camp. Eight additional setups display the 45 help slots including the no-op, twelve formations and eight ranks. Edited names include Luna, I, Khalid and eight W’s. The preset test changes the player to Mikhail and checks Khalid’s fixed tactics.

The ordinary, swap and roster traces agree across 6,885 samples, including party memory, selected IDs, page state, event and random cursor. The preset test matches 314 of 315 samples. At sample 90 the parent has updated 7E:F01E–F020, while Forsythia still has the three previous values. All 4,096 bytes agree again at 91. The retained before and after snapshots check the exact three-byte difference. All three returns to the field agree visually. The 89 image pairs check lettering, screen regions outside the text and returns. Four numbered placeholders have offline coverage only. Full campaign play and hardware checks remain for Phase 7.

Run `python3 -B -m unittest tests.test_tactics` to check the retained evidence and `python3 -B -m tools.forsythia` to reproduce the private pair.
