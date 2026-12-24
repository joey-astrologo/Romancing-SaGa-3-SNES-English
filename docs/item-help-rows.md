# Complete inventory descriptions

[Six additional Mesen examples](../work/item-help-rows/index.html) · [Juniper audit and first comparison](item-help-trial.md) · [Private builder](../tools/item_help_rows.py)

All 30 items with native descriptions now display the complete English Steam wording in this private trial. Twenty-four retain the original line breaks. The other six reflow whitespace at word boundaries. The game already uses three-row panels for weapon skills. Reusing that height means these items need no second page or automatic timer.

| Item | Steam item_help | Original rows | Trial rows | Cells per row |
| --- | --- | ---: | ---: | --- |
| Panacea | 4 | 2 | 3 | 6, 10, 12 |
| Depetrifier | 5 | 2 | 3 | 6, 7, 7 |
| Faerie Stone, Celestial Dust and Everfrost Crystal | 6–8 | 1 | 2 | 5, 12 |
| Eraticator | 241 | 1 | 2 | 5, 10 |

Panacea reflows the final two sentences after “Cures” to preserve the descriptor and fit the 208-pixel rows. The three rows consume all 28 cells of the native 1,792-byte staging allocation. Depetrifier inserts a line break between sentences. The other four line-break changes are carried forward from the [first trial](item-help-trial.md). Eraticator’s final sentence is verbatim Steam English. Its claim about acting while carried still needs SFC gameplay verification.

## Implementation

The [wrapper](../asm/item_help_rows.asm) checks the four item source offsets at the shared equipment and inventory call `C5:6B3E`. In those cases the existing reader receives a short list with one placeholder per line. The map helper at `C5:DD91` gives each row its actual width. The staging helper at `C5:DDA3` replaces each placeholder before upload. Other calls continue to the first trial. The extra code and masks occupy `5A:4000–57FF`. The builder verifies the original mirror through `5A:5FFF`, the expected hook bytes and the exact direct-transfer parent `28bace80`.

On closing a menu, `C5:69E5` hides the panel but leaves the height byte at `7E:57B7` active. The wrapper restores the native height before hiding. The equipment case can still use the source pointer. The inventory heading sometimes overwrites that pointer. Bag exits instead look up the current page and row using the same calculation as `C5:798A`. There is no new scratch RAM. The original pager and skill tables remain intact.

## Validation

The private cartridge digest is `d1a472649ce93de38d833dfd082f0a75a181e4202770edc2a58256184c091b02`. The 60 paired screenshots on the original expanded control `05774d11` and this trial verify all help rows, all 15 observed weapon skill rows, the extended border tint and unrelated screen areas. The 261 shared route records match, including item selection and dialog height dispatch. The additional text row draws are checked separately by pointer, width, buffer destination and visible ink. The original equipment route enters Faerie Stone before the first test stack is seeded.

The [exit driver](../tests/mesen/item_help_exit.lua) closes the equipped Faerie Stone panel and then closes the bag once on each of the four extended records. Over 2,001 consecutive samples, the four clock bytes, RNG state, position, display mode and HDMA settings match except for the extra 16 units of height while one of the longer descriptions is visible. All five closes restored the native height on the same frame. The [field return](../work/item-help-rows/exit-check/return.png) matched the control PNG exactly. These checks cover selection and cancel. They do not establish item use, sale, shop display, acquisition, every menu transition or other emulators.

Run `python3 -B -m unittest tests.test_item_help_trial tests.test_item_help_rows` and `python3 -B -m tools.item_help_rows` to recheck local data. The following records fresh evidence with Mesen and WLA-DX.

```python
from tools import item_help_rows as rows
parent = (rows.r.WORK/"elm-tests/trial.sfc").read_bytes()
folder = rows.r.WORK/"item-help-rows-repeat"
plain = rows.replay(folder, parent)
print(rows.gallery(folder, plain, parent))
```
