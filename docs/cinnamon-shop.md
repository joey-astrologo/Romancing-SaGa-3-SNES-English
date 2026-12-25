# Shop preview digits

[Paired images](../work/cinnamon-shop/recheck/index.html) · [Results](../work/cinnamon-shop/recheck/results.json)

Private overlay on corrected Cinnamon `e245e2ff`. The trial is `4ad6e41413244cee8525a662c5b70cd2d46f79a1fc96c3baf9dc3dc4c5fc4876`. It keeps the native two-cell right edges of x=128 for attack and armor and x=112 for shields. The percent sign, defense placeholder, row positions and color math stay in place. The existing 10-pixel shop digit masks also center a narrow glyph such as 7 in its cell.

## Scope and evidence

The driver loads the real two-member Myules save and supplies the shop dispatcher arguments and initial bag for catalog 2. Controller input handles all menu movement and transactions after entry. This is an assisted shop visit. The paired recordings use Mesen.

| Route | Fields checked | New transfers | What the route exercises |
|---|---:|---:|---|
| scan | 24 | 15 | Ten Buy entries, Sell, Balm help, one and two-digit attack, physical and magical defense |
| sale | 13 | 6 | Quote two Broadswords, cancel, buy one for 600, sell one Dragon Scale Coat for 4,999. The wallet moves from 2,100 to 1,500 to 6,499 |
| shields | 23 | 16 | Defense plus evade, missing defense, 0 and 99 percent, switch back to armor |

All three runs leave the shop and select items through the ordinary Inventory menu. They match the control on all 10,983 sampled state frames. Each of 93 paired snapshots checks the whole party block, including inventory and funds, sprites, palette and a reconstruction of all 65,536 VRAM bytes. On settled shop screens the verifier also checks the complete image after accounting for the exact old and new glyph pixels, including the blue strip's even-pixel color effect. Outside the shop the checks use the actual video buffers because Mesen can take a PNG on a neighboring animation frame.

The 37 extra transfers take up to 2,856 additional master clocks during blanking. Each finishes by scanline 242. The latest unrelated transfer on both images ends at line 261. The verifier requires matching frame numbers for native draws and brightness writes, preserves every preexisting secondary upload, and rejects a change in any non-preview completion line. The non-shop path still traverses a small guard before the original wait. These are frame comparisons on the exercised routes, without a claim of identical instruction timing or exhaustive shop coverage.

## Storage and guards

The three hooks at C5:6BC3, C5:6D97 and C5:6EE4 run after the original decimal conversion. The routine keeps the wait at C5:F955. It leaves the packet untouched outside mode 8, for an unfamiliar packet size or if the secondary queue is busy. It reads the two formatted tile IDs and combines the last two phases of the shop digit masks into 128 bytes per row. No new persistent state is used.

The code occupies 5A:E000–E54D. The overlay checks the entire reserved 4 KiB against the unchanged mirror and checks for new direct long call, jump, load and store signatures into the range. Four matching byte strings already occur in the stock data at file offsets 185DC2, 3B2327, 3BB5DC and 3CB687 plus their mirrors. They predate expansion, and the Mesen data-read guard saw no reads there through the new bank on any of the six runs. This check does not exclude a computed pointer on another route.

An early experiment used tiles 330–33F, which the quote overwrote with the tail of the selected item name. The tested version places its digit pairs at tiles 310–31F, or VRAM bytes 7100–71FF. The two ten-cell skill rows from 2BE finish before tile 30E. Shield icons use 12 cells, and the checked armor icon path uses at most six cells. The shop quote starts at 320. Ordinary item help can reuse the full area after the corresponding stats close. The verifier checks this reuse on Balm and also accounts for inactive tiles left over after a sale.

## Recheck

Run `python3 -B -m unittest tests.test_cinnamon_shop` to use existing evidence. For a fresh serial capture use a new directory.

```python
from tools import cinnamon_shop as t
base = t.menus.source()
image = t.apply(base)
root = t.ROOT / 'fresh'
t.replay(root, base, image)
print(t.gallery(root, base, image))
```

For a combined image, pass the same build without this overlay as the control. The standalone tests also compose the shop on the private Settings layer and check the Formation guard.
