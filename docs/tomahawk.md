# Tomahawk in battle and in the technique menu

[View the paired screenshots](../work/tomahawk.html) · [Source and skill references](skill-help.md) · [First battle command panels](battle-techniques.md)

Ellen now calls **Tomahawk!** in the battle bubble. Her technique list shows **Tomahawk** in red. The help box uses the two-line draft from the skill review.

> Throw your axe at one foe<br>
> like a boomerang.

The name is the remaster's. The sentence is a short English adaptation of the SFC help. It describes the observed single target and keeps the boomerang comparison. Range restrictions and other skills still need review.

## Drawing

| Location | Original data | English result |
|---|---|---|
| Battle bubble, 256 × 224 | Skill 38 in hex at FD:29F0 | 269 dark pixels in Bold. The game still draws the exclamation mark separately. |
| Technique list, 512 × 448 | Same ten-byte record | 538 red pixels including vertical doubling. The icon and cost stay in place. |
| First help line | FD:64E8, 11 cells | 141 of 176 available pixels in width, 1,150 foreground pixels |
| Second help line | FD:64F5, 7 cells | 91 of 112 available pixels in width, 852 foreground pixels |

The [assembly](../asm/tomahawk.asm) hooks the battle caller at C2:CC1A. The speech palette uses level 1 for text and level 2 for the solid background. The code replaces two 160-byte tile strips in the original bubble at 7E:A110 and 7E:A310. It only runs for the observed name, origin and width. A first version returned from drawing one tick late. After measurement the revised code skips the first single-byte glyph of the temporary Japanese rendering and restores the source pointer before returning. The Commands control and standalone trial complete this call at tick 11473.

The menu uses the existing fixed-cell reader from the shop translation. The hooks at C5:D7A3 and C5:DDA0 check the original name and help pointers. The help rows also require the original cell counts. The lookup tables, costs, input handling and stored descriptions remain unchanged. New code and tiles occupy parts of C5:2E80–2EFF, D6:AE00–B1B7 and FF:EE40–EFFF.

## Verification

The [Mesen replay](../tests/mesen/tomahawk.lua) boots from the project's reset fixture with FF save RAM. It follows the original Tomahawk inputs through the first victory. The old Japanese replay reaches the menu after two encounters. On Commands that same schedule is still in battle at the old capture time. This route presses Select at 13320, immediately after the first fight. The menu draws the name at 13533, selects skill 38 in hex at 13651, and shows its help at 13740. The controller sequence leaves combat state, encounter flags and game memory under game control.

The [checker](../tools/tomahawk.py) pins the Commands control, the tested image and all eight draw entry and return ticks. It checks the full 2 KiB speech buffer and all three 1,152-byte menu buffers, including untouched bytes. It compares the foreground for every new label and requires identical screen pixels outside the text regions on the bubble, list and help captures. Both observed help text palette shades count as ink.

Nine combat samples check the selected weapon and skill, target, WP and enemy HP. The wolf and fairy targeting masks, rotated axe sprite and full damage frame retain the Japanese references. The trial spends one WP and takes the fairy from 88 HP to 7. The command and WP panels match Commands before selection, while selected and on the next turn. The separate actor header can change in the combined preview.

Run `python3 -B -m tools.tomahawk` for paired captures and `python3 -B -m unittest tests.test_tomahawk` for the [offline checks](../tests/test_tomahawk.py). The frozen Commands control has SHA-256 `473f60784d08cef117f89546904ed2d9de904650d4ff83d295c2e4fd0bd41b5f`. The standalone Tomahawk trial has SHA-256 `a49da41da511e41134d87bf4f85f9ce8c5fb97f550d06627387b6d359acef6ce`. For a combined image use `tools.tomahawk.run(root, baseline, image)` and `tools.tomahawk.verify(root, image)` with the Commands control.
