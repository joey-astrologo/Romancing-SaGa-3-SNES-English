# Exact Steam wording in the Skills and Spells panels

[Compare both Mesen trials and inspect all 145 layouts](../work/help-fidelity/index.html) · [Review measured widths and source IDs](../work/help-fidelity/report.json) · [Rowan text audit](system-fidelity.md)

**Aim and Parhelion fit their existing help allocations.** All other descriptions need more room if the complete Steam wording, including the bracketed description of the action, is retained. The [trial](../tools/help_fidelity.py) uses the unchanged Rowan cartridge. It introduces no input, menu or timing changes to the game.

| Layout | Skills | Spells | Total |
| --- | ---: | ---: | ---: |
| Fits the original line lengths | 1 | 1 | 2 |
| Fits after allocating two full lines | 41 | 18 | 59 |
| Requires a third line | 57 | 21 | 78 |
| Requires a fourth line | 4 | 2 | 6 |

## Measurements

The five Rowan list replays provide 252 distinct help draw records at C5:DDA0. Their source addresses, cell counts and staging offsets agree with the original records. Of the 145 descriptions, 38 have one native line and 107 have two. Individual lines range from 3 to 13 cells. The help area begins at x=272, y=350 in a 512×448 capture. The second line starts at y=382. A 13-cell row allows 208 pixels, with two such rows occupying 1,664 bytes of the 1,920-byte staging buffer.

The diagrams use the project’s Bold font and two provisional square brackets with double vertical strokes. They use the existing left-aligned compressed text placement. Wrapping keeps the full descriptor together, breaks only at spaces and checks that rejoining the lines reproduces the unmodified archive string. That includes a repeated space in skill 111 and a trailing space in 134. The article in Aim remains a later editorial question.

The full-width estimates assume a renderer capable of allocating two complete rows regardless of the Japanese text length. The buffer size alone cannot establish correct mapping, palette, transfer cost or room in ROM. Only the two original-allocation trials were displayed in Mesen. The extra panels in the diagrams have no implemented navigation. A wider help renderer would need testing before committing to a paging design.

## Assisted trials

- [Aim in Rowan](../work/rowan4/skills/113.png) and [the display trial](../work/help-fidelity/trial/skills/113.png) show SFC 113, Steam skill_help 114. The trial uses 204 and 171 pixels in the 208 and 176 available.
- [Parhelion in Rowan](../work/rowan4/spells/204.png) and [the display trial](../work/help-fidelity/trial/spells/204.png) show SFC 204, Steam skill_help 205. The trial uses 181 and 124 pixels in the 192 and 144 available.

The [Lua wrapper](../tests/mesen/help_fidelity.lua) runs the original assisted equipment and spell fixtures. It checks each complete old foreground plane before replacing the corresponding bytes in work RAM at C5:DDA3. The temporary masks disappear as the game redraws the menu. Loading Rowan without the script restores the normal wording.

The comparisons matched all 93 menu captures and 128-byte actor records, with 14 Khalid and five Thomas walking-pose differences limited to three known poses per character. The checks require exact ink coordinates in the two revised descriptions and unchanged pixels elsewhere outside those portraits. The original event and menu traces match, including cursor movement and wraps. All 221 draws were checked before and after, accounting for the changed bytes until overwritten. Running the replacement inside the debugger carries no timing evidence for a possible cartridge implementation.

## Gameplay questions

Keep the following records on a separate review list before installing new wording. These are differences between available sources. No attack behavior was inferred from the display fixture.

| SFC ID | Skill | Verification needed |
| ---: | --- | --- |
| 57 | Headsplitter | Steam English says long range. Steam Japanese says near. Both Japanese descriptions mention weakening the enemy, which English omits. |
| 75 | Dead-on | Steam English describes an attack and Japanese describes a guard. Both describe a counter. |
| 135 | Flash Arrow | English says a single foe at long range. Steam Japanese says all foes at near range. SFC Japanese also names all enemies. |
| 156 | Thunder Kick | Japanese uses an expression for speed. Verify elemental damage before interpreting the English phrase literally. |
| 164 | Tiger Break | Steam English says near range and Japanese says long. |
| 192 | Water of Life | Both Japanese descriptions mention sleep and paralysis recovery at higher proficiency. English omits those effects. |
| 193 | Libation | Steam English says long range and Japanese says near. |
| 210 | Glamor Glow | Both Japanese descriptions mention attraction in addition to raising charm. English describes only the increase. |

The five conflicting descriptor rows come from checking type, range and target across all 145 bilingual records. The extra effect questions are selected reading notes. They do not exhaust possible differences in behavior.

## Reproduce

Run `python3 -B -m tools.help_fidelity` to verify the existing private captures and rebuild the gallery. Run `python3 -B -m tools.help_fidelity --capture --output work/help-rerun` for two fresh assisted Mesen runs in a new folder. Both require the original five list recordings under `work/rowan4`. Run `python3 -B -m unittest tests.test_help_fidelity tests.test_system_fidelity` for the focused tests.
