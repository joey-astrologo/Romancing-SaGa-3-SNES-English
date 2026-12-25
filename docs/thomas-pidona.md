# Thomas and the Pidona jewel

[Controller frames](../work/thomas-pidona/complete/index.html) · [Measurements](../work/thomas-pidona/complete/report.json) · [Earlier assisted branches](pidona-clue.md)

Thomas can complete the jewel quest and get back outside the inn on Cinnamon. The route uses only controller input from power-on. The player picks Thomas and types Luna on the keyboard. No SRAM progress, state load, flag override, name injection or party substitution enters the recorded replay. Exploratory runs used snapshots to find the route. A separate cold Snes9x run checked the resulting 137,415-frame button sequence.

## Route

1. Take the supplies in the camp and head north through forest 253. Cross the log bridges on 2A3, then take the east exit to Podorui. Seven battle victories precede the town.
2. Head northwest through town, then cross the snow on the eastern bridge. Enter Castle Leonid. After the audience, walk up to the throne again for the northern cave hint.
3. Return to Podorui and select the cave north of town on the local map. Entering 07A suffices. The player can walk straight out. The opening flag in the high nibble of 7E:F4AA changes from 3 to 5 as event 4E9 runs. Steam commands 46306 and 46309 agree with the original. Return to Leonid for the report of victory.
4. After the Loanne audience and Grandfather’s request, exit the house and select Myules. Head down the stairs and cross the harbor to the ferryman. Choose the first of Thomas’s two options. Walk left on deck to start the escorted visit. Thomas arrives at his relatives’ house.
5. Leave the upstairs room. Return through the front door to catch the moving servant on the red rug. Speak to the man in pink at the pub. Buy a single Pidona Jewel at the shop and close both menus. The shopkeeper now gives the free-night password.
6. Choose the middle option at the inn. Walk around the left side of the upstairs table and take the stairs. Advance the exchange and return outside.

## Dialogue to translate next

| Event | Steam lines | Evidence |
| --- | --- | --- |
| 4D8 | 45561 | The question at the gate, before the party goes in |
| 4D9 | 45591, 45617, 45640, 45655, 45658, 45670, 45708 | Leonid and Monika, with 45655 and 45708 supplying waits |
| 4DF → 4E1 | 46082 | Leonid’s cave hint |
| 4DF → 4E2 | 46106, 46119 | The victory report followed by B59 |
| B5E | 72290, 72317, 72324, 72358, 72365, 72385 | Grandfather’s assignment to find the missing daughter of House Claudius |
| 4C9 | 58118, 58167, 58178 | The arrival and welcome to Pidona |
| 4CC | 58223 | The explanation of the family relationship |

The local source check reconstructs all 21 Japanese records against their original speech offsets and checks the Steam English. The gallery lists the exact text. Keep “Velcome” as printed at 45591 pending review. Hilda is literal. The remaster extends Leonid’s introduction beyond the original cut at his name. Steam 45617 drops Mikhail’s name and 45658 drops the direct title. For 46119 the original mentions Mikhail and Loanne twice across the report, while Steam streamlines the second half. Grandfather’s 72290 uses the current party leader. Both 58118 and 58167 carry NPC slot 03. Follow the remaster's references while retaining live names. No dialogue or ROM changes are part of this study.

The controller route proceeds from the audience to the hint without an observed bedroom conversation. The cave entrance, ship crossing and forced walk to the family house have additional logic. Keep these calls and test ordinary travelers separately when inserting the text. This run covers one hero with one edited name.

## Checks on Cinnamon

The tape SHA-256 is `fb5d3fc6af62a9a41c71dd5ad15f6a73c7ee9706780148d147694268f0b8aa2e`. Frame numbers in the trace identify state after that frame. The last column gives the button for the next frame, with 255 for no press.

| Frame | Observation |
| ---: | --- |
| 29,437 | B3E in the first forest |
| 69,101 | Town map 06F |
| 72,896 | Leonid’s gate triggers 4D8 |
| 84,811 | 4E9 takes Thomas to the northern cave |
| 109,503 | 4E2 transfers to B59 after thirteen battles |
| 112,356 | B5E begins |
| 117,238 | 4C5 limits Thomas to Pidona or leaving |
| 119,392 | 4C9 starts the voyage |
| 123,085 | Room 2ED in Pidona |
| 126,467 | 52D selects 52E using flag 33=C |
| 128,609 | The man in pink sets B7=1 |
| 130,221 | The shop charges 500 of 3,120 aurums |
| 130,639 | Item EC present, shopkeeper sets B7=2 |
| 131,650 | The innkeeper offers 86C, including the free option |
| 132,322 | B7=3. The room costs nothing and the jewel remains in inventory |
| 133,823 | The upstairs exit triggers 531 |
| 136,062 | B7=4 |
| 136,221 | Control returns on map 000 at (216,168), with 2,620 aurums and one jewel |

## Paired Clove replay

The final Snow correction in Clove (SHA-256 `5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b`) passes the original Cinnamon tape. Both recordings use Snes9x 1.63 and the same initial blank SRAM. Every WRAM hash agrees through frame 126,465. The first expected difference is the English servant script at 126,466. The route, coordinates, active events, buttons, party leader, funds and release state agree on every frame. Twenty full memory samples also match across 7E:F000–F4FF and at the RNG word 7E:0914.

The pub updates B7 at 128,618 in English, nine frames later. The shop does so at 130,643, four frames later. Both updates precede the same button presses. Interpreter call depth differs on twelve frames during the inn quote and the apology. Thirteen of the 71 paired images change. The upstairs room and final street view match exactly.

**Review item** — the one-person English quote displays “1 aurums” and “the 1 of you.” This study keeps the live values and the existing English intact. The solo visit costs one aurum if paid. The recorded free option deducts zero.

### Earlier regressions

The initial Clove and Nutmeg cartridges match each other on this tape but diverge from Cinnamon. The first permanent battle seed difference at 42,073 leads to a different third victory frame and prevents the fixed movement tape from reaching the inn. The intermediate Scratch correction first differs at frame 52,492 while drawing from $2CE8. A subsequent correction first differs at 90,975 while drawing from $3350. Both shifts occur before a later encounter proceeds differently. The final corrected cartridge fixes these divergences. This is why the route checks include all thirteen forest and snow victories.

For a new capture, prepare the two local cartridges under the paths in `tools.thomas_pidona.IMAGES`. The output path must be fresh.

```sh
python3 -B - <<'PY'
from tools import thomas_pidona as route
root = route.ROOT.parent / "repeat"
for label in ("cinnamon", "snow"):
    route.record(label, root)
print(route.gallery(root))
PY
python3 -B -m unittest tests.test_thomas_pidona
```

The tracker reads the snow trace after verification. The replay checks this route and name. It does not cover every hero or alternate fight order.
