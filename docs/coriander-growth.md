# Party growth notices on the Thomas route

[Compare both layouts](../work/coriander-battle/comparison.html) or inspect the paired [wide](../work/coriander-battle/single/index.html) and [tall](../work/coriander-battle/second/index.html) replays. All pictures are actual Snes9x frames at the same scale. The parent is Coriander with the [reward timing correction](rosemary-battle.md#item-timing-correction), beginning `26970de5`. The trials remain independent. The builder requires an explicit layout argument.

| Local Steam system number | English line | Party window | Representative frames |
|---|---|---|---|
| 331 | Bow Level Up! | 10,05 | 57,825 and 65,275 |
| 326 | SP Increased! | 0E,15 | 61,125 |
| 330 | Spear/Shortsword Level Up! | 0C,15 | 104,694 |

Coordinates are hexadecimal. The Steam entries are checked against both languages in the private archive. Bow uses the exact words with its line break reflowed. The ink has 14 clear pixels on both sides. SP, as written in Steam, has 28 and 29. Earlier translations elsewhere still use WP. These two trials concern the specific party positions above.

The spear line measures 151 pixels in Bold. Only 144 flat pixels exist between the old borders. The trials therefore preserve the wording and original letter spacing by changing the border. Both keep the pointer over the character in red.

- **A**, SHA prefix `e03c8f32`, extends the left end of the frame 32 pixels. This keeps the top of the notice below the nearby fighter and leaves margins of 13 and 14 pixels.
- **B**, SHA prefix `22d56271`, raises the top border by 16 pixels. It reaches the nearby fighter's feet. It keeps the Steam line break, with 24 pixels on each side of the first line and 48 each side of the second.

## Rendering and timing

The two fixed calls at `C2:CDD7` and `C2:CE34` select the same Japanese suffix 11 hex. A fixed table lookup restores the original pointer, index and high accumulator byte. It retains the existing JSL return addresses. The readers check the original row, column and growth type. Other positions return to the existing `D8:DB70` and `C0:FF0D` renderers. The exact timing proof covers the recorded positions. No separate timing claim is made for all possible actor and row combinations.

The code and graphics use confirmed copies of original data in 61:E310–EEFF, with no overlap with the clock fix in 61:E230–E25F. Relative to this parent the edited regions are exactly the two eleven-byte entries, three routines and three graphic blocks. Every entry point and strip pointer is checked before installation. An earlier code location 61:E300 was avoided because it also occurred in unrelated data.

An initial trial requested four rows from the original panel creator. It spent two additional frames building the frame and also affected another actor. Both retained versions instead build the original panel first. A copies the left ends of the borders into their new positions and extends the middle. B moves the upper border and supplies two rows of text and the side pixels. The redraw borrows time by drawing a shorter Japanese suffix under the English tiles. The function restores the input pointer, pen and glyph count before returning. The first visible segment on frame 104,685 and completed picture on 104,686 follow the existing top-to-bottom transfer. Those two phases are checked separately. The frame is gone again by 104,701.

## Evidence

The same controller input runs from power-on through all 137,415 field observations. The page verifies all 129,416 battle observations. At 61,109 the old temporary glyph pointer is FD:9A5F and the new one is FD:9A61, with the same actor, width and random value. This is the sole changed sample in that trace. It occurs five frames before the finished SP notice becomes visible. All 63 complete checkpoint comparisons match for CPU and audio. At 61,131 the earlier SP picture remains briefly in video memory while the work buffer is being cleared.

All 148 changed work RAM frames and the changed bytes within them are pinned. The verifier checks the graphic strips against the cartridge, the exact glyph masks against the font and every pixel outside the panels. The 2,519 detailed video samples differ on only the 66 intended frames. Party, position, controls, resulting event, all ordinary route pictures and final state samples agree. Both trials use the same cold control. Only the spear routine and its art differ between them.

The automated checks run with the private inputs and recordings available.

```sh
PYTHONPATH=. python3 -B -m unittest tests.test_coriander_growth -v
```

Use `tools.coriander_growth.parent()` to produce the corrected parent and `apply(image,layout)` with `"A"` or `"B"` to select a trial. For a new combined pair run `replay(root,control,trial,layout)`, then `verify(root,control,trial,layout,write=True)`. Omitting the write flag rechecks existing reports and pictures. The campaign comparison is `route(root,session,digest,layout)`. The private layout comparison can be regenerated with `compare(write=True)`.
