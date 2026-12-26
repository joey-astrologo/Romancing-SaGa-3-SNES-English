# Loanne’s government status panel

[Before and after](../work/hibiscus/paired/index.html) · [Spacing comparison](../work/hibiscus/paired/index.html#spacing) · [Boundary readings](../work/hibiscus/paired/index.html#balance) · [Measurements](../work/hibiscus/paired/results.json) · [Lobelia check](../work/hibiscus/joined-z/results.json)

This private layer translates the panel below the government choices. The SFC put Populace and Industry on the same line. Their longest English values would overlap. The new layout uses the original empty line to give each rating one row. Funds stays on row four.

## Sources and scope

The [builder](../tools/hibiscus.py) checks the original bytes and the Japanese and English cells of the local Steam database. Names, punctuation and all 21 rating values use Steam. The one-aurum case follows the earlier singular decision. All status tests run on the regular-resolution 256-pixel event screen.

| Script | Steam records | Visible content |
| --- | --- | --- |
| 911 | 53770, 53773, 53777, 53781, 53785, 53789, 53793, 53795 | Populace, Joyous, Happy, Content, Indifferent, Dissatisfied, Upset, Angry |
| 912 | 53799, 53802, 53806, 53810, 53814, 53818, 53822, 53824 | Industry, Ideal, Strong, Sufficient, Normal, Insufficient, Weak, None |
| 913 | 53828, 53831, 53835, 53839, 53843, 53847, 53851, 53853 | Prestige, Best, Strong, Sufficient, Normal, Insufficient, Weak, None |
| 90F | 53716, 53737 | Funds and aurums |

There are 26 distinct visible records across four scripts. Three formatting records are tracked separately. Steam 53730 groups ordinary numbers with commas. Steam 53732 expands ten-thousand units with four zeros. Steam 53735 expands hundred-million units into hundreds of millions. The English renderer works from the values actually supplied by the SFC commands 3E, 4F3D and 4F3E. It never recalculates the balance. The local Steam strings document the display format. They do not establish the remaster’s rounding behavior.

The help descriptions in 951–953 map to Steam 55516, 55530 and 55547. Each Steam record includes two manual pauses. The SFC has one in Main and Domestic and two in Military. The status-only trial leaves these Japanese. The [separate Help trial](#government-help) translates all three.

## Spacing and inherited behavior for later review

B is the selected spacing. It gives ordinary full amounts an eight-pixel step with two empty foreground columns between adjacent six-pixel digits. A uses seven pixels and one empty column. For 100,000,000 the selected ink occupies x64–141. The currency starts at x149. At a ten-pixel step the same figures would need 94 columns in an 80-pixel area. The separate high-resolution menu rule remains in effect.

Both versions use a two-cell prefix for abbreviated millions. In “1,200 million aurums” the first digit starts at x64. The final zero ends at x93. Three empty columns precede “million” at x97, then five empty columns precede “aurums” at x133. Moving those figures two pixels left would clip the first digit. Retain the current fit for now. If that gap still looks tight during final review, the words and the number would need to share a different cell boundary.

The SFC gives a lower display value at several boundaries. The test reads the returned digit bytes on both cartridges and checks the corresponding English ink independently.

| Stored balance | Original readout | English readout |
| ---: | --- | --- |
| 1 | 1 | 1 aurum |
| 10,000 | 10000 | 10,000 aurums |
| 50,000 | 4万 | 40,000 aurums |
| 50,001 | 5万 | 50,000 aurums |
| 100,000,000 | 9999万 | 99,990,000 aurums |
| 100,010,000 | 10000万 | 100,000,000 aurums |
| 1,200,000,000 | 12億 | 1,200 million aurums |

The game keeps the full amount at 7E:F31C. These are injected values including the 32-bit extreme. Natural reachability of every sampled balance has not been established.

## Timing and controls

The [Snes9x driver](../tools/hibiscus_run.py) restores the verified Julian throne checkpoint at 136,300. Temporary flags at F484 open 90B. For rating and amount cases only, the driver sets F4E2, F4E6, F4E7 and F31C at 136,565 after the game checks for other policy events. There are 26 funding cases, 15 boundary inputs and 12 menu routes. The routes cover all six main choices, B, three tax decisions, the Domestic help option and the Full Power screen. These are assisted tests. They do not establish a normal Mikhail campaign or cover the long-term effects of decisions.

An early translation first waited at 136,679, one frame late. It missed a single-frame B at 136,680 and a three-frame press beginning at 136,678. The final version reserves four cells for each rating, discards one leading blank in the six-cell numeric form, and changes the saved return address to skip redundant display branches. The full row and menu finish on the original frames. The visible script stack advances at different times during painting. Each redraw has six transient event-ID differences at the transitions from 911 to 912 and 912 to 913.

[Verification](../tools/hibiscus_check.py) covers 43,260 frames per build, 54 status redraws and 121 images per build. All 15 presses of B, lasting one, three or twelve frames, have the same acceptance on both images. Eleven exit and four remain on the menu. The logs agree on the complete list of primary waiting frames, inputs, active flags, location, random cursor, clock, purse and hashes of F000–F4FF. Visual checks verify the rendered English foreground and pixels outside the panel. Mesen checks 3,072 event selectors and 229,379 marker samples. The change is confined to four selector entries and 84 marked blocks.

## Implementation and timing regression

The status scripts occupy 53:3268–32FB, 53:9A40–9B6E and 53:9B90–9BFD including terminal bytes. The builder checks original mirrors, long references, script slots and marker occupancy. Only the existing bank 53 fallback at 53:6FBD changes. The depth selector at 5D:31F0 checks the event before entering the [amount renderer](../asm/hibiscus.asm) at 6B:D900. The renderer verifies event 913, the saved return and limit for 90F, the RAM buffer size and current position. The source formatters and their returned bytes remain unchanged.

An early fallback added time to 8DF at the inn and later disturbed the Yarmouth encounter. Filtering earlier events before B6C changed B6C’s timing instead. Both earlier candidates are retained as diagnostics. The final hook leaves the B6C match path intact. The old depth-two miss took 132 master clocks. The new jump, comparison, taken branch, TXA, untaken branch and short jump take 32 + 24 + 22 + 14 + 16 + 24 = 132 clocks. X is zero at the original depth-two entry and five at depth three. The depth-three fallback still uses the original reject path, with no claim of cycle identity for unobserved calls.

The [independent Kalmia test](../tools/hibiscus_join.py) compares the 54,350-frame controller campaign with and without this layer. Its full trace matches byte for byte, including B6C, the inn, battle and all recorded RAM hashes. The Lobelia test repeats the assisted government checks on the joined image.

| Cartridge | SHA-256 |
| --- | --- |
| Iris pilot control | `dfbed6e4fcf10cf4643ee9600195522f1c7ba2ffd87bf4e9ca47313f5452011a` |
| Hibiscus | `b51f3a1dec826b1c7de0c7838272a54690f2c052737c2eff5be8d8adbc4e5303` |
| Kalmia plus Hibiscus | `a1135079c7693e794d262c5af58991b5e4a24ea372df08f641e565e7d680963a` |
| Lobelia | `e6a300de25d469ad5d5497e9eba2f9009c67b10e7c046ce35cd80f3f901f7c08` |

## Reproduction

With local data, WLA, Mesen and the project’s Snes9x library, regenerate the reports and run the checks.

```sh
python3 -B -m tools.hibiscus_check
python3 -B -m tools.hibiscus_join
python3 -B -m unittest tests.test_hibiscus
```

Use fresh output paths to repeat the emulator runs.

```python
from tools import hibiscus_run as run, hibiscus_check as proof, hibiscus_join as joined
folder = run.ROOT / 'repeat'
run.replay(folder / 'paired')
proof.gallery(proof.verify(folder / 'paired'), folder / 'paired')
joined.cold(folder / 'campaign')
joined.timing(folder / 'campaign')
joined.replay(folder / 'combined')
joined.verify(folder / 'combined', paired=folder / 'paired', campaign=folder / 'campaign')
```

## Study log

December 25–26, 2026, Eastern time. Work started around 23:32 and ended at 00:03. No user decision blocked the work. The two preliminary timing candidates were retained separately. The corrected Kalmia replay took 23 seconds, the revised standalone captures and probes 62 seconds using unchanged controls, and the new joined captures 42 seconds. Nine tests across Hibiscus and Gardenia passed in 11 seconds. The 26 records and four scripts were provisional at handoff. The lead tracks promotion and keeps the three formatting-only entries separate.

## Government Help

[Side-by-side recordings](../work/hibiscus/help/index.html) · [Paired checks](../work/hibiscus/help/results.json) · [Primrose checks](../work/hibiscus/help/primrose/results.json)

The [Help builder](../tools/hibiscus_help.py) checks three additional Steam entries against complete SFC scripts. The English text keeps Steam’s punctuation and both player-controlled pauses. Each page starts at the top of the original 224-pixel window. The largest advance is 214 pixels. All pages use at most three of the four rows.

| Script | Steam | Calling menu | Pauses on SFC and Steam | Row widths on pages 1 and 2 in pixels |
| --- | ---: | --- | --- | --- |
| 951 | 55516 | 910 main | 1 and 2 | 212, 214, 110 / 174, 156, 98 |
| 952 | 55530 | 916 Military | 2 and 2 | 199, 154 / 129, 159, 139 |
| 953 | 55547 | 937, 939 and 93A Domestic | 1 and 2 | 197, 178, 174 / 116, 104 |

Steam’s Japanese text adds a line break before Diplomacy in 951 and two breaks in 953. Removing only those breaks reproduces the source bytes, including the final redraw and return. 952 matches without exceptions. Steam’s English newline after the first Military pause starts a fresh page. The leading spaces after a pause in the other two entries disappear at the new left margin.

The first Main page fills all 14 cells in its first two lines. The game then wraps automatically. A first trial inserted additional line breaks, which scrolled the opening line off the screen. The corrected encoder relies on the automatic wrap for those two lines. The [pixel check](../tools/hibiscus_help_check.py) compares every white text pixel in the entire panel against the Bold glyph advances. The rejected captures remain in `work/hibiscus/help-double-wrap`.

The selector entries at 41:2E95–2EA3 direct the three events to 55:EA90–EDC4, including terminators. The new markers are at 6C:A632–A698. The original Japanese scripts, button handler, CPU hooks and balance logic stay intact. The Mesen check compares all 3,072 selectors and 473,605 marker samples with Lobelia, with exactly three new redirects and 165 new marked positions. There is no new dispatch code.

### Recorded behavior

The [driver](../tools/hibiscus_help_run.py) uses the same assisted Julian checkpoint as the panel study. A and B both advance the text. Two versions of each of seven routes cover main Help, the short Military list, funded and castle Military lists, and all three Domestic lists. Eight extra checks press B before opening Help, including the case where both policies are at maximum. Those complete traces and pictures are identical to the control.

The three-frame press at 137,340 occurs on both builds for Military and on the English build only for the added Main and Domestic pauses. The first wait starts 14 frames earlier for Main, six earlier for Domestic and two later for Military. The Military second wait starts eight frames earlier. In each visit the shared final press at 137,620 starts the original status redraw at 137,623. All 38,760 frames per build agree on event number, party hash, purse, random cursor, clock, position, active flag and call depth. The two funded routes reach the same advisor branches in 961. The five other routes return to 910 and leave the menu with B.

The 116 images per build include the six Help pages, their entry menus and their return screens. At frame 137,900 only, returning from either shortened Domestic list shows 76 different pixels in two animated lights. Their colors and positions match the unmodified control one frame earlier. All remaining pixels match the same frame. The separate Primrose recording matches every English screenshot and the entire per-frame RAM and controller trace, including these light phases.

| Cartridge | SHA-256 |
| --- | --- |
| Help on Lobelia | `3c09240cd1dcc61fbbf1ab041f6a6a125ccc33bcb7e1ad6084a0064752d514d2` |
| Primrose | `2efd2de3668996806e56b911de04b3b2af9b7a8ba8dcd328f4201b65e27e0a26` |

To recheck existing evidence, run `python3 -B -m tools.hibiscus_help_check` and `python3 -B -m unittest tests.test_hibiscus_help`. To repeat in a fresh directory, use the existing verified checkpoint and the local Lobelia and Primrose builds.

```python
from tools import hibiscus_help_run as run, hibiscus_help_check as proof, kalmia_probes
folder = run.h.ROOT / 'repeat'
run.replay(folder)
run.phases(folder)
run.bypass(folder)
kalmia_probes.record(folder / 'route', (folder / 'test.sfc').read_bytes())
proof.gallery(proof.verify(folder), folder)
run.joined(folder / 'primrose')
run.joined_bypass(folder / 'primrose')
proof.joined(folder / 'primrose', reference=folder)
```

December 26, 2026, 00:03–00:13 Eastern. No user wait. Three additional Steam records in three scripts were provisional at handoff. Thirteen tests across Help, Hibiscus and Gardenia passed in 15 seconds. These assisted tests establish menu behavior and the relevant return branches. They do not establish natural access to the throne as Mikhail.

## Invitations and policy limits

[Advisor comparisons](../work/hibiscus/advisors/paired/index.html) · [Earliest cancel](../work/hibiscus/advisors/paired/index.html#timing) · [Measurements](../work/hibiscus/advisors/paired/results.json)

The [advisor builder](../tools/hibiscus_advisors.py) takes Primrose `2efd2de3` as its control. The new candidate is `9e02f5c76366b7f9040abbd4d0634363d14c7a5ad8e1d975f9d3e5301d41ef87`. It adds eleven Steam records in five scripts. The two identical sets of answer labels each have their own source IDs.

| Event | Caller | Steam | Trigger in the assisted test |
| --- | --- | --- | --- |
| 938 | 937 | 54773 | F4E6 and F4E7 both FF, then Domestic |
| 954 | 90B | 55565 | F4E3 set to 80 |
| 956 | 955 | 55596, 55607, 55609 | F4C3 set to 00, treasury at least 10,000 |
| 957 | 955 | 55637, 55646, 55648 | F4C3 set to 02, treasury at least 10,000 |
| 958 | 955 | 55675, 55689, 55691 | F4C3 set to 04, treasury at least 10,000 |

The SFC stores an extra blank before the maximum-ratings response and omits Steam’s line break before the request to send reinforcements. The Japanese cell check accounts for just those differences. All English words and punctuation are preserved, including “A 10,000 aurum cost” and “Maybe I'll head out.” For later editorial review, the former is Steam’s unhyphenated wording.

“Not necessary.” uses the entire 80-pixel field, without dropping the period. The longest answer is “Surrender the outpost.” at 121 of 144 available pixels. The advisor’s longest line is 184 of 224. The first drills message has a second English page, preserving both Steam pauses. When the final line has been advanced, the original 4D 28 window transition still waits for another press before showing choices. A separate recording with no further press confirms this on both builds.

### Controls and outcomes

The [driver](../tools/hibiscus_advisors_run.py) uses the verified Julian seat checkpoint with temporary access flags. These checks do not establish a normal Mikhail campaign. The [verifier](../tools/hibiscus_advisors_check.py) covers 13 paired scenarios, 24,600 frames and 79 images per build. On every frame the event number, stack depth, activity, position, clock, random cursor, party hash and purse match. The controller tapes differ only by one three-frame press on the extra English drills page. The final choice input on frame 137,810 is shared. A separate nine-case affordability test checks each invitation with 9,999, 10,000 and 10,001 aurums. All three use the original 10,000 threshold.

All three first answers change 50,000 to 40,000. Drills and Ryblov enter map 262 in the injected Julian state. Reinforcements continue at FC:A937. B and the second answer each keep the full amount. Refusing reinforcements sets F4C3 to 07, just as on Primrose. These checks stop after the immediate transition. They do not establish the subsequent campaign or battle results.

| Screen | First Japanese wait | First English wait | First selectable B in Japanese | First selectable B in English |
| --- | ---: | ---: | ---: | ---: |
| Both ratings at maximum | 136,877 | 136,877 | — | — |
| Departure | 136,342 | 136,340 | — | — |
| Drills | 136,523 | 136,520 | 137,370 | 137,374 |
| Ryblov | 136,531 | 136,527 | 137,370 | 137,374 |
| Outpost | 136,523 | 136,523 | 137,374 | 137,377 |

The English answers take three or four additional drawing frames. A one-frame B at the original Japanese opening can be too early. At that point the English bottom line is still incomplete and there is no selected row. In all six language and invitation combinations, a one-frame B on the first ready input works, while a tap one tick earlier is ignored. A ten-frame hold beginning at the Japanese opening also works on both. The 32 additional timing recordings pin those cases. No dispatch or input code was changed. On some drills shots the two wall lights match the previous frame from a separate run of the control. The verifier compares them against those exact pixels and the rest of the scene at the same frame.

The earlier 22 Help and bypass routes also pass on the advisor image. Their 38,760 frames and 116 screenshots differ only in the expected script locations, internal memory and newly translated windows. Both funded lists reach their corresponding advisor.

### Storage and verification

The new scripts occupy 55:F058–F0AB and 55:F570–F987. The latter starts after 637 ends at F56A. The marker bytes occupy 6C:A6EB–A6F5 and 6C:A78E–A810. The builder checks live events, original mirrors, long references and marker occupancy. The Mesen sweep verifies 3,072 selectors and 473,605 marker samples against Primrose with five new selector entries and 189 marked positions. The script prefixes and outcomes, payment commands, original SFC data and existing code readers are unchanged.

Run `python3 -B -m tools.hibiscus_advisors_check` and `python3 -B -m unittest tests.test_hibiscus_advisors` to recheck the local evidence. For a fresh capture use the same verified Primrose build and checkpoint.

```python
from tools import hibiscus_advisors_run as run, hibiscus_advisors_check as proof
folder = run.ROOT / 'repeat'
run.all_checks(folder)
proof.gallery(proof.verify(folder), folder)
```

December 26, 2026, 00:13–00:23 Eastern. No user wait. The five scripts and eleven records were provisional at handoff. Seventeen tests across the advisor, Help, status and government menu work passed in 18 seconds.

The [Rosehip repeat](../tools/hibiscus_advisors_join.py) on `559cf439` reproduces all 13 invitation and 22 Help recordings, including 63,360 complete RAM hash samples and 195 screenshots. See the [combined result](../work/rosehip/559cf439/advisors/results.json). Use `tools.hibiscus_advisors_join.verify()` to recheck.

## Domestic policy and diplomatic aid

[Side-by-side recordings](../work/hibiscus/policy/aligned/index.html) · [Treasury boundary](../work/hibiscus/policy/aligned/index.html#limit) · [Measurements](../work/hibiscus/policy/aligned/results.json)

This [separate overlay](../tools/hibiscus_policy.py) uses the Quince reader on Primrose. It leaves the player’s selection rules in the original scripts, adjusts the byte counts that skip translated destination labels and preserves each conditional call. The local Steam data supplies 32 records across ten scripts. They include separate source IDs for each Quit option. There are 31 choice labels and one instruction.

| Events | Steam records | Visible text |
| --- | --- | --- |
| 93B, 93C | 54813, 54839 | Quit for each policy |
| 93D | 54868, 54876, 54884, 54892, 54900 | Rock-Bottom, Special Sale, Retail Price, Pricy, Outrageous |
| 944 | 55052, 55056, 55060, 55062, 55080 | Justerm, Stanley, Lance and both Quit options |
| 945 | 55140, 55144, 55148, 55150, 55168 | Vanguard, Yarmouth, Faros and both Quit options |
| 946 | 55228, 55232, 55236, 55238, 55256 | Zweig, Pidona, Divine Order and both Quit options |
| 947 | 55300, 55308, 55316 | 100,000, 200,000 and 300,000 |
| 949 | 55352, 55360, 55368 | 1 million, 2 million and 3 million |
| 94B | 55404, 55412, 55420 | 10 million, 20 million and 30 million |
| 94F | 55500 | Send a diplomat to improve political ties. Increases national prestige. Select how much to donate. |

Steam uses “Pricy” and “Rock-Bottom”. The destination names have no bullets. Steam adds a bullet to Quit in the destination list. The other lists retain their existing bullets. Numbers use the ordinary resolution event font. The 10-pixel digit rule is for high-resolution fields.

The English instructions retain three lines. The first advances 214 pixels and fills all 14 cells, so the window automatically moves to the next line. Blank cells on shorter lines and rows preserve the original timing for every donation screen. The location list usually opens on its original frame. Divine Order needs five cells where the Japanese label used four. Zweig takes one fewer. When one of those two destinations has been removed and the other remains, the menu opens one frame earlier or later. The dynamic list still displays the right choices, highlights the correct selection and sets the flag for the original destination.

### Inherited discrepancy for editorial review

The Full Power list shows **10 million** in Steam and **１０００万** in Japanese. The SFC commands in 94B and 94C both use `96 80 98 00`, or **9,994,390 aurums**, for the check and the charge. The English version keeps both the original label and the original game values.

| Treasury before | First donation available | Treasury after selecting it |
| ---: | --- | ---: |
| 9,994,389 | No | 9,994,389 after Quit |
| 9,994,390 | Yes | 0 |
| 9,994,391 | Yes | 1 |
| 50,000,000 | Yes | 40,005,610 |

These numbers come from 7E:F31C in the two runs. The first set of menu pictures can show “0 aurums” because the fixture sets the requested balance on frame 136,840 after the status window has already appeared. The next redraw uses the new balance. No conclusion about the remaster’s actual charges follows from the source text.

### Coverage and controls

The [assisted driver](../tools/hibiscus_policy_run.py) uses Julian’s verified throne checkpoint. It sets the government access flags, assigns a balance and optionally sets the existing treaty bits in F4E5 or F4E3. The [checks](../tools/hibiscus_policy_check.py) exercise every combination of the three treaty bits for each power level. On the complete lists, the controller selects each destination and each amount. Additional cases exercise partial budgets, empty lists, cancelling and donating at the exact threshold. Domestic cases cover both kinds of policy and each of the five tiers at 150,000, 300,000, 600,000, 1,200,000 and 2,500,000.

The 74 regular visits cover 131,640 frames and 552 screenshots per image, including 39 successful transactions. Every recorded input, event, location, active flag, clock and random cursor agrees. The tests check all four rows of the destination and donation menus, all six Domestic rows, exact glyph masks, selection colors and pixels outside the affected windows. The outcome compares all 1,280 bytes at F000–F4FF, the chosen treaty bit and the exact deduction.

Longer Domestic tier names finish drawing between one and six frames later when funded. With only Quit available they finish one frame earlier. During construction of this list the call depth and counter may temporarily differ. For all 50 frames from 137,100 through 137,149 the verifier reconstructs the F000–F4FF digest from the settled menu snapshot, recorded clock and the upper nibble of F4C2. The counter must include every available tier in order. The older and newer snapshots agree again before the tested selections.

Ten additional paired checks cover early B on the two fully funded Domestic menus. A one-frame press at 137,145 works only in the Japanese version. The English list still lacks its last row then. The first accepted English tap is 137,151. A ten-frame hold beginning on 137,145 cancels both. This small difference comes from the actual display time. No input handler was changed.

### Reproduction and storage

Quince `4c36eec3` is the standalone control. Policy candidate `a6160d53055cb2e62748deb213843675901872a31d49bea8da3454bcef75e37f` occupies 4D:8248–88B3. Its 163 glyph markers use 51:A669–A736. Mesen checks all 3,072 selectors and 74,184 cursor and bank samples. Quince's relocated Help demonstration uses part of the same address range in a separate diagnostic image. It must never be layered with this trial.

Run `python3 -B -m tools.hibiscus_policy_check` for an existing report or `python3 -B -m unittest tests.test_hibiscus_policy` for the guard, source, gate and emulator tests. To capture fresh evidence, use a new directory.

```python
from tools import hibiscus_policy_run as run, hibiscus_policy_check as proof
folder = run.ROOT / 'repeat'
run.final(folder)
proof.gallery(proof.verify(folder), folder)
```

### Policy proof on Rosehip

The follow-up ran 00:24–00:36 EST on December 26. All 74 visits and 10 boundary inputs repeated over Rosehip `559cf439` and council `0f4889c5`. [Recorded totals](../work/hibiscus/policy/rosehip/results.json) carry the same 32 provisional messages across ten relocated scripts. No new player pause was added. Four independent policy tests passed.

`tools.hibiscus_policy_join.verify()` compares the paired results against the original standalone study. For later builds, call `capture(directory, cart)` then `joined(directory, cart, digest)` from that module. The latter checks every original script and marker write plus the complete trace and each sampled screen against the council run.

## Military proposals and research

[Paired pictures](../work/hibiscus/military/final/index.html) · [Timing and payments](../work/hibiscus/military/final/results.json) · [Script builder](../tools/hibiscus_military.py) · [Verifier](../tools/hibiscus_military_check.py)

December 26, 00:36–00:49 EST. This private layer adds **22 provisional active Steam messages** and **one SFC result from an inactive Steam event**. Editorial acceptance remains pending. It replaces 18 script entries on the Redbud council image `0f4889c5`. The independent result is `03a994bd`. Scripts occupy `4D:88B8–92DA` with 462 text markers at `51:A737–A87B`. The guarded script bank remains the only text reader. No interpreter or shared battle patch is included here.

| Event | Local source | Visible change |
|---|---|---|
| 91C | 54082, 54089, 54091 | Castle outpost, price and deploy choices |
| 91D | 54120, 54130, 54132 | Mercenaries, price and hire choices |
| 91E | 54166, 54174, 54176 | Tactics research, price and two choices |
| 920–923 | 54222, 54233, 54244, 54255 | Four formations |
| 925–927 | 54275, 54289, 54303 | Info Leak L2, Decoy and Info Leak L1 |
| 929–92B | 54323, 54337, 54351 | Perfidy, Info Leak L3 and Smoke 'Em |
| 92D, 92F | 54371, 54399 | Info Leak L4 and Trebuchet |
| 92E | 54385–54388, inactive | Info Leak L5 |
| 930 | Shared continuation of the 13 awards | End of each result and a manual pause |
| 936 | 54730 | Insufficient funds |

The Steam and SFC Japanese checks account for automatic 14-cell line endings and the SFC spelling 煙りぜめ where Steam has 煙ぜめ. Steam's commented event `;mili332` still supplies the full L5 text, compared with army order 42 and the native flag logic. In particular, SFC 92E's existing branch targets 927 if its check succeeds. The patch retains that branch, the test of the low nibble and the write to the high nibble. In the recorded grant, byte `7E:FAE3` moves from 00 to 20 in both images. L5 is excluded from active message counts.

### Timing, spacing and limits

The initial translation displayed some choices up to 14 frames early. The final version restores elapsed time by writing empty cells at row ends and on the blank line above a price. The castle proposal takes two lines. The longest line of text is the 196-pixel award follow-up in a 224-pixel field. Choice labels fit the original 96-pixel window.

Each award caller now draws the full two-line message before transferring to 930. All thirteen preserve the same grant and wait. During exactly 22 drawing frames per award, the Japanese trace identifies 930 and the translated trace still identifies its caller. The original `2C` pause, rank increment, writeback and redraw remain in 930. The first three selection waits match at 137,147 for the outpost, 137,156 for mercenaries and 137,148 for research. The 13 award waits still begin at 137,504–137,520. All post-payment branches, event depths, saved-state hashes, clocks, scene, position, random cursor and inputs agree frame by frame.

The assisted failure case exposed Japanese text starting at the end of a price line and wrapping in the middle of a word. English starts on a fresh line. Four cells for “Insufficient” and two for “funds!” keep every Bold pixel. The words have three blank columns between them, versus the usual five. The latter word has a trailing empty cell in the general encoder. Omitting it preserves ink and the original seven drawing ticks including the new line break. The existing automatic wait and subsequent return match exactly. Keep this tighter word gap on the final polish list.

The paired Snes9x checks start at Julian's throne checkpoint. The test supplies access, a 50,000-aurum balance, the castle prerequisites where applicable and selected prior knowledge flags for research. The usual list suppresses unaffordable choices. For three diagnostic visits the driver lowers the balance to 49,999 only after the prompt opens. Each returns without spending. Fifteen visits charge the full 50,000 and set the expected ability, mercenary or outpost bits. Three explicit negative choices and three B presses preserve the treasury. The 24 visits check 43,200 frames and 147 screenshots per image. They establish outcomes for these assisted states, without claiming a natural campaign order for every award.

The test suite also checks the 3,072 selectors, 74,184 reader probes and the entire active 4D bitmap. Run `python3 -B -m unittest tests.test_hibiscus_military` or regenerate the gallery with `python3 -B -m tools.hibiscus_military_check`. For fresh recordings, call `tools.hibiscus_military_run.replay(directory)` in a new directory and pass it to `verify` and `gallery`.

### Redbud combination

Combined image `27adfede` passed the same complete Military and policy tapes at 00:49 EST. The two modules below also expose `capture(directory, cart)` for a new recording. The joined checks bind the individual overlay bytes, the candidate digest, the full per-frame log and all screenshot files to the separate trials.

```python
from tools import redbud, hibiscus_policy_join, hibiscus_military_check

cart = redbud.read()
hibiscus_policy_join.joined(redbud.FINAL / 'policy', cart, redbud.SHA)
hibiscus_military_check.joined(redbud.FINAL / 'military', cart, redbud.SHA)
```

The two item-development proposals (931 and 933) and the weapon and armor selectors (932 and 934) remain a separate study. Steam 54421 and 54557 use a dynamic item ID. The native selector includes early exits before assigning an ID, so any later replacement must account for those paths.

## Weapon and armor development

[Side-by-side proposals and fallback](../work/hibiscus/development/aligned/index.html) · [Individual outcomes](../work/hibiscus/development/aligned/results.json) · [Script builder](../tools/hibiscus_development.py) · [Playback](../tools/hibiscus_development_run.py) · [Checks](../tools/hibiscus_development_check.py)

The isolated December 26 trial started around 00:50 EST on Redbud `27adfede`. Candidate `1b334894` uses **six provisional messages** for 931 and 933. The prompts come from Steam 54421 and 54557. Their respective affirmative and negative answers come from 54430, 54432, 54566 and 54568. All 18 weapon and 23 armor names match the inventory archive and Unity sources. They are existing names, counted once in the inventory, with no new editorial approvals here.

### Assignment and timing

The only decoded direct callers of 932 and 934 are 931 and 933. Those calls follow the pointer writes for the two product slots at `7E:F4CC` and `7E:F4CD`. The selectors examine development flags, skip known products and check prerequisites. The trial keeps those tests and every `40 00 xx` assignment in order. It changes the byte count of the skip that crosses each enlarged item branch. A matching branch draws the Steam title with its own item and returns to the original caller. The caller displays the cost, asks for confirmation, and executes the intact payment, industry and result logic. This is local to these four records. No shared item reader or save data layout changes.

The stock proposal uses a blank top row. The translation uses some of its empty cells to maintain the exact frame of the first choice. Names use the established Bold advances on a continuous line. The widest weapon proposal is “Develop Dragon Scale Blade” at 148 pixels and the widest armor proposal is “Develop Dragon Scale Shield” at 150 in a 224-pixel window. The original bullets and price align with the other Military proposals. No changes to the ten-pixel high-resolution digits are involved.

In each pair, twelve frames during the title differ in script stack depth because the title is drawn during selection. For a known item the selector draws its own title in those ticks. On fallback the reserved stock lookup runs at depth two. The test checks these differences only while drawing, verifies the exact selected assignment address and requires both scripts to wait for input on the same frame. Full input logs, scene, position, clock, RNG and saved state hashes agree. The checks compare the button ink and flash color, title and cost pixels, the entire screen outside the two text areas, control return, actual debit, product ID, development countdown and industry rating.

### Unassigned ID edge case

The last weapon checks can exit when all bits are set or when the last prerequisite is missing. Armor has an all-known exit. In the assisted conditions the existing selector then leaves the command number in the item register, displaying Faerie Stone (05) or Depetrifier (04). In the control, pressing A **spends 50,000 and writes that same ID**. The trial deliberately retains the native `3A 00` substitution in these paths. It shows “Develop” followed by the original Japanese name. Tests compare every pixel of the substituted name, its buffer and the resulting ID on acceptance. B exits without payment. The assisted states establish what the game does with those inputs. Natural reachability of the anomalous purchases remains unverified. Flag this behavior separately if an ordinary playthrough reaches it.

### Reproduction

The driver starts at Julian’s checkpoint, supplies access and funds and sets the eight research bytes at `7E:F4DA–F4E1`. An initial study in `paired` also cleared the two adjacent bytes. The final `aligned` replay preserves the original `64 00` in those bytes and checks them before and after each visit. Both trials use the same ROM digest. The 53 visits include all 41 regular purchases, two blocked-material skips, two negative choices, two regular B exits and six unassigned cases split between purchase and cancellation. The scripts use `4D:A310–AA4E` and `4D:AB70–B002`, totaling 3,026 bytes plus 739 marked cells in `51:AA82–AB69` and `51:AB8E–AC20`.

Run `python3 -B -m unittest tests.test_hibiscus_development` for source, gate, storage and playback checks. For a fresh pair in a new directory use the following.

```python
from tools import hibiscus_development_run as run, hibiscus_development_check as proof

folder = run.ROOT / 'repeat'
run.replay(folder)
proof.gallery(proof.verify(folder), folder)
```

For a later joint image with the same proposals, call `proof.capture(folder, cart)` with another new directory and then `proof.joined(folder, cart, digest)`. The joined check requires the entire overlay, every field sample and every screen in the independent trial to match.

The narrowed replay finished by 00:59 EST. It compares 90,630 field frames and 318 screenshots per cartridge. The recorded selection times, purchases and outcomes match the earlier study exactly. All 3,072 selector lookups and 74,184 reader probes passed. The 12 policy, Military and development unit tests passed together.

## Threats, letters and tax refusal

[Before and after](../work/hibiscus/threats/paired/index.html) · [Per-route timings and payments](../work/hibiscus/threats/paired/results.json) · [Source checks](../tools/hibiscus_threats.py) · [Controller driver](../tools/hibiscus_threats_run.py) · [Verifier](../tools/hibiscus_threats_check.py)

December 26, 01:07–01:19 EST. Six Loanne scripts contribute **19 provisional active Steam messages**, pending editorial review. The trial uses Verbena `613cb629` and produces `d6152df1`. No shared reader, battle outcome, RNG routine or public preview changes.

| Event | Steam messages | What the player sees |
|---|---|---|
| 915 | 53910 | Refusal when either the populace rating or industry is zero |
| 959 | 55721, 55729 | A warning from Mt. Taftan and the reply about Buné |
| 95B | 55766, 55775, 55794, 55800, 55802 | Pappenheim's demand and the choice to pay or fight |
| 95C | 55833, 55847, 55861, 55867, 55869 | Edwin's claim and the choice to pay or fight |
| 95D | 55900, 55910, 55912 | Bandits in the northern forest and the settlement choice |
| 95E | 55946, 55956, 55958 | Final army warning and the option to delay |

The builder verifies the SFC Japanese bytes against the local Steam source. For 55766 the extra Steam line break after Pappenheim is omitted for matching. For 55833 the SFC writes Loanne directly and the Steam script inserts place 08. The two named NPCs match Unity character slots 3B and 56 and the recorded native lookup buffer at `7E:D56D`. These fixed names are neither keyboard entries nor renamed party members. The English scripts draw their full names in the reflowed lines. This replaces eight ticks of deeper name lookup for Pappenheim and six for Edwin. The verifier checks each tick and the exact letters from the original. It permits no other call-depth change.

The overlay uses 2,212 bytes in `4D:DDC0–E1F2`, `4D:E770–EA0A` and `4D:EB80–ED55`. The 409 glyph markers lie at `51:B1D8–B25E`, `51:B30E–B361` and `51:B390–B3CA`. It preserves the original gates, payments, jumps and cancellation commands. All 3,072 selector entries, the Lotan kitchen ownership check and 74,184 CPU reader probes pass with the kitchen setting enabled.

### Input and layout

All four decision menus open at the original times. The battle-demand windows use the native 224-pixel width. “Settle with 100,000 aurums.” is 152 pixels, so it fits without abbreviations. The longest letter line is 200 pixels. The 144-pixel reply window fits the accented name Buné and both parts of the reply on three lines. The 96-pixel tax window keeps the leading blank row, then uses lines of 80, 75 and 58 pixels. These are recommended layouts for the final polish pass.

| Script | First frame of the decision, both builds | Result |
|---|---:|---|
| 95B | 137,786 | Pay 100,000 or keep the money and face Pappenheim |
| 95C | 137,523 | Pay 100,000 or keep the money and face Edwin |
| 95D | 137,007 | Pay 100,000 or keep the money and face the bandits |
| 95E | 137,004 | Advance to the next map or wait |

Steam splits the bandit warning into two manual pages. The harness supplies an extra three-frame A press at 136,570 in English. With no press the first page remains visible. During the following page the two torch animations match the original one frame earlier. The verifier checks independent captures at 136,629 and 136,889 whose complete traces equal the original, then compares every pixel outside the text panel with only those two torch regions at the measured phase. Once the decision opens, all surrounding pixels again match the same frames. All other shared tape inputs are identical.

The tax refusal takes ten extra drawing frames. The earliest B press accepted when the populace rating is zero moves from 136,874 to 136,884. With industry at zero it moves from 136,875 to 136,885. A B press held for thirteen frames starting at the original boundary still needs a fresh press in English. The standard later tap returns both versions to the main government menu at 137,309. The full timing list includes the shifted letter pauses and keeps the original manual advance for each.

### What was tested

The 21 main pairs cover 29,690 frames and 119 screenshots per cartridge. Eleven further pairs test refusal input boundaries and the retained manual bandit pause. The driver starts at Julian’s throne, supplies the work access flags and sets the relevant stage and available money. On the three paid threats it enables the offer by replacing the high nibble of `7E:F4C2` immediately after the original lottery at 136,341. The three unforced visits keep the original lottery result. The other three controls supply only 99,999 and likewise follow the prior military-drills path.

For each paid threat, B leaves the decision open. A subsequent confirmation still deducts 100,000. Selecting the lower answer keeps the money and reaches map 262 with the original flag and prestige change. The Abyss prompt separately allows B to dismiss. Buné's branch reaches the original destination. All trial and control traces agree on scene, coordinates, active status, clock, random cursor and saved-state hashes. The tests stop after the handoff and make no claim about naturally encountering every threat or winning any ensuing battle.

Run `python3 -B -m unittest tests.test_hibiscus_threats` for the four regression tests and `python3 -B -m tools.hibiscus_threats_check` to regenerate the report. For another independent run, call `tools.hibiscus_threats_run.replay(folder)` in a new directory and pass the same folder to the verifier. Combined builds can use `tools.hibiscus_threats_check.capture(folder, cart)` then `joined(folder, cart, digest)`.

The separate development-completion prompts 90C and 90D use Steam 53655 and 53680. They contain a live product ID from the earlier purchase. Those later completion messages remain outside this trial.

The same 21 visits, 11 timing pairs, 29,690 main frames and 119 pictures matched the isolated English evidence again on Marigold `4d5f1b84` at 01:21 EST on 26 December. See [the joined results](../work/marigold/4d5f1b84/threats/results.json). These checks cover the same nineteen Steam messages as the standalone run.

## Sundew government follow-up, 26 December 2026

The [guarded comparison](../work/hibiscus/gates/index.html) and [workshop gallery](../work/hibiscus/gates/products/index.html) use the Sundew control `3c8607d7` and the private government candidate `2901d9d7`. At 01:42 EST the guarded proof passed for 21 distinct Steam messages in eight scripts. Nineteen are the earlier crisis and refusal translations. **Two** are new. Item names are substitutions in those two messages. This study adds no separate name credits or release count.

### Why the direct trial was held

In the outpost replay the original scripts 95E and 959 check for crises and return before showing a warning. The direct Marigold trial changed the timing simply by entering the relocated scripts. Repeating the experiment on Verbena with only 959 relocated also changed the value at `7E:0361–0362`. The mixed battle and its outcome must be checked separately from the earlier dialogue. The later return message 962 started at 142,045 in that held Marigold trial and at 142,578 in the control.

The first product-only attempt on Marigold (`bd3274a2`) left 90C and 90D directly relocated. An independent comparison against 53 Marigold purchases reproduced the eight different script cursors per visit, plus small timing differences in stack contents at `7E:1F70–1F7A` on 41,216 frames. The [historical checker](../tools/hibiscus_products_idle.py) reconstructs each original WRAM hash from a second capture, substituting the measured bytes from the same frame and rejecting changes elsewhere. That study is diagnostic only. The guarded candidate requires the original full WRAM hashes on **every** inactive frame.

### Dispatch and conditions

Seven native branches retain the original selector and stock conditions. Only the path that opens a message executes the existing `4F 5C` escape. The transfer continues the prior chain at `6B:083B` with a [guard](../asm/hibiscus_gates.asm) and table in `6B:0900–096A` and `6B:0980–09D3`. The last fallback at `6B:0967` still jumps to `C0:1C8C`. Bank FC, the second opcode byte's address, end, event ID and call depth must agree. The original speaker command or advisor invocation then runs in the same dispatch from its translated copy. Script 915 remains directly selected since the refusal itself is its first action. No new command alias, event table, common renderer or saved-state field is required.

| Script | Active native instruction | Required depth | Resumed command |
| --- | --- | --- | --- |
| 90C | FC:587E | 1 | `4B 00` for a weapon |
| 90D | FC:58BA | 1 | `4B 00` for armor |
| 959 | FC:6CF1 | 2 or 3 | `09 61` |
| 95B | FC:6D72 | 2 or 3 | `09 61` |
| 95C | FC:6E6E | 2 or 3 | `09 61` |
| 95D | FC:6F4C | 2 or 3 | `09 61` |
| 95E | FC:6FE4 | 2 or 3 | `09 61` |

The first threat check goes through 954 and 955. A later check inside Work can reach 955 via 90F with the additional depth. The Mesen fixture exercises both allowed depths for the five advisor transfers. It checks every bank and every depth separately, perturbs cursor, end and event, and requires the six earlier native users to reach the same handlers. The 3,667 dispatches include 12 new positive signatures. The 3,072 direct selector results differ only at 915. All 74,184 bank and glyph probes passed with the prior kitchen calibration.

### Workshop completion

The two local Steam rows 53655 and 53680 use the same wording, line break, live product, exclamation mark and manual pause. The first line reads “You have completed”. The second gives the exact name. The 105-pixel first line and widest 108-pixel title “Dragon Scale Shield!” fit comfortably in the original 224-pixel panel. Bold bearings and spacing are unchanged. No special number or font decision is needed. Keep the brief gap before later product names in the final pacing review.

The stock script checks a countdown and pending ID, copies the item from `F4CC` or `F4CD`, and puts two copies in the warehouse. The trial uses `45 10` and bounded forward `4E` branches to choose the name from that same ID. Each branch rejoins the original `2C` wait, unlock call and clear command. The 41 ordinary products and two exceptional IDs have labels. The earlier anomalous purchases of Faerie Stone and Depetrifier retain their actual slot values here. Their natural availability remains unverified. Two deliberately invalid orders (08 for weapons and 09 for armor) exercise the original `3A 00` Japanese name fallback. No supported item invokes that fallback. The product scripts occupy `4D:72D8–7517` and `4D:B050–B384` including separators, with 222 new marked cells. The government layer has 631 markers overall.

The 49 assisted product pairs start at Julian's throne with the work flags, pending orders and applicable timers supplied. They cover single and joint orders, exceptional and invalid orders, no orders, both blocked and one waiting. Over 50,210 frames and 149 screenshots per side, checks cover exact title ink, title selection and skip counts, the surrounding pixels, every controller sample, treasury, clock, RNG cursor, warehouse additions at `F36A + item`, unlock bits, pending IDs and the restored menu. The two titles can take 3–29 additional frames before the wait begins. At the ordinary confirmation times they close on the same frames and return to the same menu. Ten more pairs test the largest shift. Dragon Scale Coat first accepts A on 136,572 in the control and 136,601 in English, two frames after either pause begins. Holding A from before completion does not dismiss either notice. Early taps can therefore land too soon on the longer display.

The other checks compare 32 crisis and refusal visits with the earlier English images and game outcomes over 39,250 frames and 141 screenshots. The 53 prior development visits now match Sundew exactly over 90,630 complete WRAM samples and 318 images. The extended outpost battle matches every one of 15,700 frames plus ten images and reaches 962 at 142,578. There is no stack exception in these comparisons.

Run `python3 -B -m unittest tests.test_hibiscus_products tests.test_hibiscus_gates` for the regression tests. Run `python3 -B -m tools.hibiscus_gates_check` to verify the stored standalone evidence and regenerate both galleries. For a fresh isolated run, call `tools.hibiscus_gates.replay(path)` in a new directory, then `tools.hibiscus_gates_check.verify(path)`.

At 01:44 EST the joined Jonquil trial `9853717c` passed all 91 government visits, 95,710 frames and 310 images against the guarded standalone evidence, including the ten additional tap pairs. The separate guard fixture also passed all 3,667 dispatches. These numbers repeat the same messages. Earlier purchases and the extended battle remain separate checks in the joined runner.

```python
from tools import jonquil as j, hibiscus_gates_check as proof, hibiscus_gates_probe as probe
image = j.read()
proof.joined(j.FINAL / "government", image, j.SHA, development=False)
probe.verify(j.FINAL / "guard", image, j.gate.event(j.s.read()))
```

## Loanne bedroom doors and Shadow

On December 26, 2026, about 01:51–02:11 EST, the Jonquil bedroom trial reached 14 provisional Steam messages in five SFC events. The [comparison gallery](../work/hibiscus/shadow/final/index.html) includes both menu choices, the order to Shadow, both reports and the final timer. The standalone image starts at Jonquil `9853717c` and produces `89120c9b`. The combined Bluebell image `046863d9` repeats this proof without adding messages to the count. Acceptance belongs to the combined review.

| SFC event | Steam rows | What the player sees |
| --- | --- | --- |
| 452 | 52477, 52481, 52483 | Rest, decline or press B |
| 453 | 52536, 52539 | Call for Shadow, do nothing or press B |
| 454 | 52555, 52568, 52578 | Mikhail's order and Shadow's response |
| 455 | 52603, 52612, 52620, 52626 | Ryblov Army and Ludwig |
| 456 | 52657, 52664 | Buné's lair on Mt. Taftan |

The source check reconstructs both languages from the local SQLite rows and checks Japanese bytes against the five Rev 1 scripts. Steam's explicit pause at the end of 52657 is handled by the SFC speaker change. The new English text keeps all words, punctuation and accents. A new manual press at 137,885 covers the second Steam page of 52568. The existing pause before a speaker change handles the second page of 52603.

### Reachability and state

A Snes9x controller tape starts from the checked Julian save state at 135,253, leaves the throne room and reaches the landing on map 04D at 136,817. The two real door tiles lead to 055 and ordinary Julian trips open neither menu. Both unassisted walks and an assisted trip with Shadow already absent have identical full WRAM traces on the two images.

The visible options are **assisted**. The test sets the low nibble of F484 to C, leaving Julian's actor and the normal trigger tiles in place. It does not demonstrate a fresh Mikhail route. The rest fixture also sets current HP and SP to 1. Both images restore SP to 9 and leave that artificial HP value at 1. Declining or cancelling changes neither. Accepting Shadow's offer sets F4E3 bit 7. With F4C3 at 1 the Ryblov report changes it to 2 and sets F4D6 to 50 hex. With F4AE at 20 hex, the Buné report changes it to 30 hex and sets F4D6 to 50 hex. With both set, Ryblov takes priority and Buné remains pending.

The twelve pairs cover 16,621 input samples apiece, 36 control images and 38 English images. Comparisons include the map, position, active script and depth, RNG cursor, clock, money, saved data, actual Bold pixels for every page, both cursor colors, surrounding scene and all final screens. The last active frame is unchanged on each ordinary tape. Rest returns control at 137,962. The order finishes at 138,352, Buné at 137,738 and Ryblov at 140,188.

### Pacing and deferred polish

* The rest question and choices occupy four rows of a standard 14-column box. The 79 and 69 px question lines leave both responses visible together. The first English prompt completes at 137,149, six samples after Japanese. Thirteen individual A taps from 137,145 through 137,157 demonstrate the same three-sample delay from completed text to the first accepted press. The six taps from 137,146–151 are still early in English. An 81-sample hold starting at 137,139 repeats after 18 samples in both, completing the rest six samples later in English.
* The 86 and 59 px choices fit the small Shadow box. The original 7 × 1 reply template scrolled a full row before the pause. An earlier split also left only “Milord!” on the screen. Template A3 uses the original fixed coordinates and tail with a 9 × 3 box. The full 102 px reply stays on its middle row. This uses standard Bold without changing tracking.
* The 195 px second line of the Buné report fits the 224 px standard window with 29 px left. The report and response keep the original speech transition and return timing.
* In the last Ryblov instruction, all three English lines (132, 139 and 131 px) finish before the manual pause. The Japanese pause starts at 139,714 and English at 139,732. Both wait through 140,041. The three automatic Japanese glyphs become three blank cells after the manual English instruction. This retains the original 32-unit delay at 140,047–140,114 inclusive, 68 host samples. The gallery shows the complete instruction on both sides of A.

### Cartridge boundaries and reproduction

Only the two live speaker commands at FB:1EE0 and FB:1F58 change to 4F5C in the native scripts. The previous fallback at 6B:0967 jumps to 6B:0A30–0A8A. It checks bank, depth zero, cursor, limit and event before continuing with the original speaker opcode in bank 4D. Other cases continue to the native destination via 6B:0A87. The 452 and 453 directory entries stay empty. Only 454–456 have direct entries. Script storage including separators occupies 4D:6710–69E8, 4D:9D58–9F6F and 4D:A030–A0E1. The 242 new markers occupy bitmap slices 51:A302–A35D, 51:A9CB–AA0D and 51:AA26–AA3C.

The isolated checks include 74,184 bank probes, 3,072 selector rows and 4,713 CPU transfers. The last set contains all 3,667 prior probes plus 1,046 new bank, depth, cursor, limit and event cases. Just two of the latter reach new text. The standalone outpost fight matches all 15,700 frames and ten screenshots, including the return at 142,578. The combined image repeats the 4,713 dispatches and matches all twelve English tapes byte for byte.

Run `python3 -B -m unittest tests.test_hibiscus_shadow` for the stored checks. Run `python3 -B -m tools.hibiscus_shadow_check` to refresh the gallery. To repeat the landing approach, use `hibiscus_shadow_run.approach(new_folder, jonquil.read())` and compare the 136,817 state against the pinned file under `work/hibiscus/shadow/entrance`. For a fresh standalone proof from that pinned checkpoint, run `hibiscus_shadow.replay(new_folder)` and `hibiscus_shadow_check.verify(new_folder)`.

```python
from tools import bluebell as b, hibiscus_shadow_check as proof
root = b.FINAL / 'shadow'
proof.joined(root, b.read(), b.SHA)
proof.cpu.verify(root / 'guard', b.read())
```
