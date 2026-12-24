# Custom English names in the battle header

For the combined build and its controller-only keyboard-to-battle test, see [Names](preview-names.md).

[Compare the Mesen screenshots](../work/battle-names.html) · [English keyboard](name-entry.md) · [Battle commands](battle-techniques.md)

This experiment adds the top-left actor header to the English keyboard trial. The name frame can grow or shrink independently of the command list below it. The WP display at the top right retains its original position.

**Use a separate save directory.** Original cartridges and earlier builds can read the English bytes as Japanese glyphs. The tests here cover Julian's opening battle and its command panels. They do not check other battles, scripted renaming, older custom saves, other battle windows or the full route from name entry to combat after a reload.

## How it works

The [assembly](../asm/battle_names.asm) intercepts the actor measurement at `C2:37A5` and draw at `C2:37CB`. It occupies `FF:F800–FA02`. Both calls require the eight-byte player field at `7E:F300`, a leading uppercase English letter and a valid sequence of keyboard bytes followed by optional padding. Drawing also checks the panel origin and width. Other sources, Japanese defaults and names with mixed Japanese and English bytes use the native renderer.

The routine reads the keyboard mapping and the same Bold widths and masks used for dialogue. It composes the glyphs directly into the two 2bpp strips starting at `7E:8440` and `7E:8640`. Each pixel retains the checkerboard unless covered by ink or outline. A W starting at offset seven can spill its last outline column into a third tile. The checker covers all nine pixels in that column for eight W's.

| Name | Width with outline | Native 16-pixel cells |
| --- | ---: | ---: |
| Abcdefgh | 50 | 4 |
| WWWWWWWW | 73 | 5 |
| IIIIIIII | 41 | 3 |
| Iiiiiiii | 27 | 3 |
| AAAAAAAA | 65 | 5 |
| Zz | 15 | 3 |
| I | 6 | 3 |

The three-cell minimum and processing all eight slots, including blank masks for padding, keep the short cases on the original replay schedule. An earlier two-cell version finished a tick early for short names, changing subsequent combat results. A five-cell frame starts drawing one tick later and finishes on the original tick in both turns. This checks the observed replay timings only.

## Reproduce the checks

Run `python3 -B -m unittest tests.test_battle_names tests.test_name_entry` for the offline checks. Run `python3 -B -m tools.battle_names` with the local sources, WLA-DX and Mesen for the temporary cartridge and gallery. The [builder](../tools/battle_names.py) takes the Commands preview with the proportional keyboard already applied. Its `edits(image)` returns physical offsets and bytes, and `apply(image)` also updates the checksum. For a combined trial use `replay(root, base, image)`, then `verify(root, base, image)` and `gallery(root)`. The control `base` includes every other patch in `image`.

1. Two fresh boots follow the opening route with the default Julian name. The [observer](../tests/mesen/battle_names.lua) records actor sources, widths, draw ticks and the entire 1 KiB staging buffer before and after each header. It saves private checkpoints at tick 10400.
2. The [assisted cases](../tests/mesen/battle_names_case.lua) replace only the eight name bytes at the checkpoint. Seven names exercise the new code. Two additional runs show how the old renderer misinterpreted the same bytes. Those two old custom-name captures are visual references only. Their native eight-cell lookup delays combat.
3. For both default boots and every new name, the verifier checks all 18 command draws, all eight actor panels across the two turns and nine combat samples through tick 12360. Khalid, Ellen, Sarah and Thomas use their original name records. The verifier compares the complete staged buffers and checks Julian's visible foreground, outline, frame, weapon list and cost. Khalid's brief panel is checked in staging because screen readback can catch it mid-transfer.
4. Ellen changes her target from wolf to fairy, spends one WP and reduces the fairy from 88 to 7 HP. The next command shows 1/9 after 1/10. The controls and trials must agree on targeting, the axe sprite and the damage image.

The standalone Commands plus keyboard and battle names image has SHA-256 `a96c96814aa83dc7acf3d14f769114264b9a7a774b0c4e73c9a47a158c2366c2`. Adding the spoken attack patch yields a separate image.
