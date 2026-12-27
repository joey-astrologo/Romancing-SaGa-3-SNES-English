# Oxalis · The Rise of Morastrum

[Paired Mesen captures](../work/oxalis/index.html) · [Cartridge checks](../work/oxalis/verified.json) · [Focused tests](../work/oxalis/tests.log)

Leave the controller idle after power-on to see all four panels. Start during the eclipse skips to the title. Both sequences used Mimosa and Oxalis with the same power state and empty SRAM. No story flags, event substitutions or input during the full sequence were required.

| Event | Steam message | First request on Mimosa | First request on Oxalis | Lines with text |
|---|---:|---:|---:|---:|
| 805 · Eclipse | 15685 | 799 | 799 | 8 |
| 806 · Archfiend | 15707 | 2,548 | 2,548 | 8 |
| 807 · Matriarch | 15731 | 4,272 | 4,270 | 11 |
| 808 · Child of destiny | 15756 | 5,367 | 5,366 | 8 |

Event 809 starts at frame 6,827 on both builds. The coast, the castle and the title reached with Start have matching image bytes. The [checks](../tools/prologue_check.py) reconstruct all four BG3 overlays from the map and tiles in VRAM, including both bitplanes. They compare every white letter pixel in the screenshot with the expected Bold foreground. The captured frames establish placement at full brightness. Review contrast during the moving highlights and reading time on 807 during final play.

## How it works

The four original Japanese records at FC:093D–0BD6 match Steam mes805 through mes808 with shared glyphs normalized and four additional kanji identified locally. The [compiler](../tools/prologue.py) checks both languages against the database. It uses the event dialogue, since the remaster’s narrative summaries are phrased differently. Steam wording and punctuation are intact. The first em dash pair spans a line break.

The game resolves each record through C0:1B4C. FF:38E5 uses that result in a separate presentation routine. The [reader](../asm/prologue.asm) replaces the start of FF:39E9, returning to the original step and transfer routine at FF:3AA6. Two-byte codes select precomposed 16 × 16 blocks. The original timing commands, controller handler, animated art, font masks and Japanese records remain in place. The four IDs have five-byte directory overrides. Reserve the 59:7588 directory, scripts and blocks in tools.prologue.layout. The guarded mirror ends before 59:B100 and excludes 59:6C00–6DFF to protect the earlier battle work.

Run `python3 -B -m tools.oxalis` to reverify the stored evidence and stage the private files. New captures use tools.prologue.capture for each build with skip values 0 and 1460 in empty folders.

## Remaining Phase 4 leads

- The title options already read NEW GAME and CONTINUE. The idle route after 809 reaches B4C. Inspect the later demonstration and the original staff roll. The 855 remaster credit entries include staff of the newer release. The 18 entries tagged end_credit_old are placeholder screens. Neither is a verified list of the 1995 staff.
- The tournament bracket at C5:CA21 loops through twelve team IDs in 0700. C5:CA65 reads eight bytes per entry at FD:5960 for the name. Steam has 16 teams. Entries 1 and 11 share the same Japanese name but have different English names. Keep their IDs separate. The match results were handled in [Polyanthus](polyanthus.md).
- Check the remaining map graphics, regional names, special menus and tutorials against the cartridge. Separate interactive menu text from field dialogue. The 17 remaster region names alone do not establish 17 visible SFC labels.
