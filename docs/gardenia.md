# Government choices at the throne

[Azalea and Gardenia side by side](../work/gardenia/paired/index.html) · [Combined Iris run](../work/gardenia/iris/index.html) · [Measurements](../work/gardenia/paired/results.json)

This private trial translates the choices after “No. I've work to do.” in Loanne. It uses 31 distinct local Steam records for 18 labels in 12 SFC event scripts. The count includes separate occurrences of Help, Quit and Average. Nothing here changes the published build.

| Version | SHA-256 |
| --- | --- |
| Azalea | `41f0348c7daaf9ccb965db286b0f543cc15425ac01693bf972087b796b1ea197` |
| Gardenia | `21aa2e24135c213971b33661066d8458407b33aea765dfcdfacd52b8e610b413` |
| Iris pilot | `dfbed6e4fcf10cf4643ee9600195522f1c7ba2ffd87bf4e9ca47313f5452011a` |

## Matching and placement

The [builder](../tools/gardenia.py) verifies each Japanese bullet and label against the original script bytes. It checks the corresponding Steam English and newline cells, retains all SFC commands, and routes the changed scripts through the existing event directory and Bold reader. Every spelling, period and abbreviation comes from Steam.

| Script | Steam rows | Visible entries |
| --- | --- | --- |
| 910 | 53745, 53747, 53749, 53751, 53753, 53755 | Military, Domestic, Diplomacy, Taxes, Help, Quit |
| 914 | 53870, 53872, 53874, 53876 | Light Tax, Average, Heavy Tax, Quit |
| 916 | 53929, 53935 | Help, Quit |
| 917–91B | 53983, 54004, 54027, 54050, 54072 | Mercenaries, Tactics R&D, Weapon Dev., Armor Dev., Castle Def. |
| 937 | 54756, 54758, 54760, 54762 | Social Policy, Industry, Help, Quit |
| 939 | 54780, 54782, 54784 | Industry, Help, Quit |
| 93A | 54794, 54796, 54798 | Social Policy, Help, Quit |
| 943 | 55012, 55014, 55016, 55018 | Low Power, Average, Full Power, Quit |

Keeping the original 16-pixel bullet cell forced an extra row for Social Policy. The trial draws the same bullet with the label, uses one space after it and omits one empty pixel before the bullet. The first ink lands at x=16 or x=152. Tactics R&D is widest at 75 foreground columns including the bullet in an 80-pixel area. All rows retain the standard Bold letter advances. Blank trailing cells preserve the timing of the Domestic rows.

Script ranges in bank 53 are 9230–934E, 9868–99F9, A7B8–A8AB and B030–B0F3 inclusive. The builder checks the original mirrors, occupied event slots, markers and possible long references before writing. The first marker reader's upper limit moves from 9860 to 99F9. Mesen verified all 3,072 selectors and 229,379 marker samples. Only the 12 script entries and 114 marked text blocks changed. The SFC source remains in place. A test strips those English blocks and compares every remaining script byte with its Japanese counterpart after removing the original labels.

## What the controller tests prove

The [unassisted Snes9x approach](../work/gardenia/iris/index.html) uses the Salsify Julian tape from power-on. Azalea and Iris agree on all 136,827 trace rows including inputs and full RAM hashes, all four screen captures and the 136,300 checkpoint. Julian encounters event 908 on that route.

[Government tests](../tools/gardenia_run.py) branch from the matching checkpoint. The driver temporarily sets the two bytes at 7E:F484 to 0C 00 to select 90B with Julian still present. This proves menu behavior under assisted access. A normal Mikhail approach is still unverified.

* The six choices on the primary menu and B lead to the expected submenus, help, or field control. The ordinary closures and the returns to the field agree on timing.
* Setting F4E6 or F4E7 to FF exercises each shorter Domestic list. Setting both reaches 938, which has no new labels here.
* With no investment funds, Military offers only Help and Quit. A temporary 50,000 at F31C after choosing work exposes four orders. Setting F4C3 to 04 and F4CF to 10 in that case allows Castle Def. while skipping Mercenaries. The runner selects each of the six entries in both lists. These flag combinations are fixtures.
* For Domestic, Diplomacy and Taxes the runner selects all four entries from the full lists. It checks the destination script and screen. Further policy actions and long-term effects were outside this test.

The [verifier](../tools/gardenia_check.py) checks 39 paired visits, 46,730 frames per image and 250 screenshots. It verifies Bold foreground pixels, the red cursor, all pixels outside the option rows, controller input, scene, position, activity, random cursor, clock, purse and party state. It also checks every new record appears in a verified screenshot. All 39 assisted visits on Iris agree with Gardenia, including all 125 screenshots and the complete frame traces.

The primary menu, Domestic, Diplomacy and Taxes wait on the original frame. Mercenaries takes five cells instead of three. Shorter Help and Quit rows offset this when Mercenaries is present. Without it Military starts waiting two frames earlier. In the three early-cancel tests B is held for three frames beginning on the original waiting tick. The two lists without Mercenaries also return to the primary wait two frames earlier. Both images accept the button and reach the same eventual field state.

During Military there are 76 differing samples of F000–F4FF across the 39 pairs. The only changed byte is F4C2, the temporary choice counter. There are 64 during list construction across eight visits and 12 while processing the two early cancels. The verifier checks the individual bytes and exact timing of these differences. All other samples of that range agree. This is frame-level evidence on Snes9x. The lower status panel, help pages and subsequent policy descriptions remain Japanese.

## Reproduce

Run from the workspace with the private local ROM, database, Salsify evidence and installed cores. Existing recordings can be checked and reports generated with these commands.

```sh
python3 -B -m tools.gardenia_check
python3 -B -m tools.gardenia_cold
python3 -B -m unittest tests.test_gardenia
```

For a fresh run use empty folders. The first two functions below record a standalone comparison and verify it. The remaining calls repeat the separate Iris check.

```python
from tools import gardenia as g, gardenia_run as run, gardenia_check as checks, gardenia_cold as iris

base = g.parent()
paired = g.ROOT / 'repeat' / 'paired'
joined = g.ROOT / 'repeat' / 'iris'
run.replay(paired, base, g.build(base))
checks.gallery(checks.verify(paired), paired)
iris.cold(joined)
iris.menu(joined)
iris.gallery(iris.verify(joined, standalone=paired), joined)
```

## Trial log

December 25, 2026, Eastern time. The menu study started around 23:14, with first captures at 23:16. The final evidence runs occupied 23:25:30–23:28:39 alongside analysis. This includes about 64 seconds for standalone menu pairs, 27 seconds for selector and marker checks, 51 seconds for the cold pair and 35 seconds for assisted Iris checks. The first launcher needed its two parent directories created before selector recording. The selector checks were rerun after that correction. Verification and documentation finished at 23:32. No user decision or approval wait blocked this work. The 31 records and 12 scripts are provisional until the lead promotes the combined image. None was counted as accepted by this standalone study.
