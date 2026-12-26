# Julian’s Princess Guard decision

[Before and after](../work/chicory-palace/paired/index.html) · [Measurements](../work/chicory-palace/paired/results.json) · [Savory](savory.md)

Chicory adds 13 Steam entries in nine palace scripts. It brings the experimental total to 566 entries across 197 scripts. These later visits are separate from the eight openings counted in Cumin. The trial inherits the two provisional Sorrel layouts.

## From power-on

Each Snes9x recording begins with fresh SRAM and the default Julian. The route follows the original journey to the palace. The full controller recordings run for 135,253 frames each on Savory and Chicory. Each pair agrees through the approach to B5A at frame 132,631. The only added input is a three-frame A press starting at 134,375 for the pause in Steam entry 72972. During that pause two rows of the previous invitation are still visible. They scroll away when the player advances. Keeping the SFC trailing newline prevents a stray name above the choices.

| Answers | Last event | Control returns | Map and position | Flags at F482 |
| --- | --- | ---: | --- | --- |
| My pleasure. | B5B | 134,702 | 051 (104, 296) | c00000000000 |
| Decline, then You can rely on me. | B5B | 135,002 | 051 (104, 296) | c00000000000 |
| Decline, then I’m sorry. | B68 | 135,132 | 04B (248, 152) | c11110000000 |

Both builds match on event sequence, activity, map, position, clock, random cursor and party data. The working RAM, script address and limit can change. Japanese name lookups briefly use one more stack level. The checks compare every white or highlighted letter in the sampled English windows against the Bold font. Outside the windows, only the animated lights can differ on paired shots. The frame at the extra pause has no counterpart. All 19 final pairs are byte-identical PNGs.

## From checkpoints

Eight replays start on Julian’s stairs at frame 130,077 and take the double refusal. They inject the default name bytes, typed Julian, I, W, Li, Luna, JulianA or eight W’s. The pictures at the door and when Monika appeals to Julian agree exactly between the two ways of spelling Julian.

The other eight pairs start after the throne fight. A temporary flag selects B60 or B61 and is restored at entry. The B61 cases also set Monika as leader and supply default Monika, typed Monika, I, Luna or eight W’s. The two Monika spellings agree at the invitation and both parts of the recommendation. Each English run adds one five-frame press at 81,699. Mikhail returns at 82,877 on map 04F and Monika at 82,940 on 056. Reaching these branches from power-on remains unverified.

The three B60 cases exercise ordinary entry, a carry across the low word and a nested return. At frames 82,840 and 82,841 the original treasury command increases the four-byte balance at F31C by 1,000,000. The two starting balances are 0 and 65,535. The nested test supplies the return bytes `28 0E FB 28 0E` for 412. Both builds preserve them through the treasury operation. At the end the inactive cursor equals its limit 0E28 with an empty stack. Its bank remains FC on Savory and 53 on Chicory. Neither recording resumes that script during the rest of the check.

## Source and storage

All nine native scripts remain intact. The builder compares all 13 Japanese spans to the supplied game, checks English wording and pauses against the Steam database, then copies the intervening gameplay commands. Steam includes a punctuation mark absent in the original invitation. The builder accounts for it only during matching. The two inline replies in B60 and B61 each center “Understood.” in the 144-pixel row.

| Script | Steam records | File range through separator |
| --- | --- | --- |
| B5A | 72155, 72188, 72190, 72206, 72208 | 53CE98–53CFFE |
| B60 | 72542 | 53CC48–53CDBE |
| B61 | 72723 | 53FB30–53FC3E |
| B68 | 72841 | 53F750–53F7DA |
| B6E | 72953 | 53E508–53E5FB |
| B6F | 72972 | 53F2A0–53F3CE |
| B71 | 73007 | 53E298–53E2B9 |
| B72 | 73013 | 53F3F8–53F40C |
| B73 | 73022 | 53F068–53F09F |

The builder guards each region against the original mirrored data, previous scripts, marker bits and known long references. The selector tests check all 3,072 script lookups and 229,379 marker results. Nine script slots and 186 new text markers change. The private image has SHA-256 `88415474e8ef349580fb4d00e2f2ab9b4305bd24ede075905e14e835d3bfe69d`.

## Reproduction

Run `python3 -B -m tools.chicory_check` to rebuild in memory, check the recordings and regenerate the report. Run `python3 -B -m unittest tests.test_chicory` for the negative controls as well. To repeat the captures in an empty directory with the retained upstream checkpoints, use the following calls with a fresh Path named root.

```python
from tools import chicory_run as run, chicory_assist as assist
run.record(root / "control", run.parent(), False)
run.trial(root)
assist.record(root / "assisted")
```
