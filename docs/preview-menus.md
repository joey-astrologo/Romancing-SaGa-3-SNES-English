# English shop and battle preview

[Open the ROM](../build/latest-build/RS3-English-Menus.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Menus.ips) · [Shop screenshots](../work/shop-prompts.html) · [Weapon comparisons](../work/battle-weapons.html) · [Separate keyboard trial](../work/name-entry.html)

Choose **RS3-English-Menus.sfc** in `build/latest-build`. The four-event Pilot files in the same folder are an older reference. For patching, apply the Menus IPS once to the clean headerless Japanese Rev 1 cartridge. Use a separate save for the preview.

This build adds shop prompts and three battle weapons to the [expanded preview](preview-expanded.md). It retains English passages in 52 events, all 255 inventory labels and the moving MISS, STUN and BLIND graphics. It still has the Japanese keyboard. The [English keyboard](name-entry.md) needs more work on save compatibility and how other screens draw custom names. Most story events, battle techniques, character labels and equipment stats still use Japanese.

## What to look for

Follow [Julian's opening](playtest.md#fastest-way-to-see-english). In the first battle, look for **Khamsin**, **Longsword** and **Hand Axe** as you move through the party's weapon commands. The command box fits its widest row. Longsword now gets 66 pixels and the other two keep 82. See [how the battle routine works](battle-weapons.md). Other commands and equipment combinations still need testing.

The [shop gallery](../work/shop-prompts.html) follows a purchase and a sale from the first selection to the new balance. The test opens shop 2 from Katarina’s menu and supplies eight item stacks. It gives her 5,000 aurum on the buying route. The ROM itself leaves the menu, starting money and items alone.

| Action in Mesen | Result on both cartridges |
|---|---|
| Ask for two Broadswords | The quote rises from 600 to 1,200 |
| Cancel the purchase | The wallet stays at 5,000 and the game keeps the reserved zero-count slot |
| Return and buy one Broadsword | One sword enters the bag and the wallet falls to 4,400 |
| Offer one of two Dragon Scale Shields | One remains and the wallet rises from 100 to 5,099 |
| Try to buy a Broadsword for 600 with only 100 | The list stays open and all nine recorded slots and the wallet stay unchanged |

### Shop lettering

The [shop routine](../asm/shop.asm) redirects two calls at `C5:A69E` and `C5:A6C0` that preload eight header cells and 21 action cells. It leaves the common character reader and all original item records in place. The [builder](../tools/shop_prompts.py) packs 17 unique 16 × 16 cells into the original 1bpp tile order. Zero pointers delegate to the game for spaces, symbols and untranslated prompts. The two short headings share their second English tile with the longer action labels. The code uses 103 bytes starting at `C5:F960` and the table and tiles use 608 bytes at `D6:A400`.

The remaster’s system entries 780, 782, 783 and 806 supply Item Shop, Buy, Sell and the unit marker x. The visible ink of Item Shop and Inventory needs 52 and 50 pixels respectively. Each heading has only 48 pixels, so the preview uses **Shop** and **Items**. The longer choices read **Buy items** and **Sell items**. **In use** leaves space between the equipped count and the right edge. All use the original Bold spacing. These prompts and headings do not cover special shop requirements, magic shops or all stock lists.

## Forest and camp

The [controller-only comparison](../work/field-dialogue-review.html) reaches six existing English passages across 11 visits with Julian, Khalid and Mikhail. It covers two trips through the woods and the fight with Garuda. The menus and expanded builds agree on all 23 captures and 48,720 sampled frames. In Julian’s route both reach a pause in event `854` one frame earlier than the four-event pilot. They catch the next A press and the map changes 30 frames earlier. All three arrive at the same destination. The [route notes](field-dialogue.md) describe the timing and a separate difference in optional encounters. This comparison adds coverage without changing the dialogue.

## Reproduce the checks

Follow the [regression setup](regression.md#run-locally) and run

```sh
python3 -m unittest discover -s tests -v
python3 -m tools.plus_check --menus --jobs 6 --preview
python3 -m tools.field_dialogue
```

The menu checker prints its working directory. To validate those files again, run `python3 -m tools.plus_check --menus --recheck "<run directory>"`. Add `--preview` to export after verification.

The menu checks compare 16 pairs of 512 × 448 shop screens, including selection colors, all visible item names and pixels outside the translated fields. The traces must agree on draw calls, frames, balances and nine bag slots. The weapon checks cover three panels, eight row timings and nine combat samples. A first implementation delayed Longsword by one tick and changed the Tomahawk damage roll. Drawing that row directly restored the original action, WP and damage. The [two assisted victories](../work/post-combat-review.html) separately check Gwayne and the Abyssal Naga against Japanese Rev 1, including the menu, HP, result branches and both replies.

The full [expanded preview checks](preview-expanded.md#reproduction) also apply. The first run reused earlier controls for unchanged Japanese and pilot cases, with fresh captures for the candidate, both sides of the shop and boss routes, the battle panels, opening storage observations and saves. These tests do not cover a full playthrough or physical hardware.

| File | SHA-256 |
|---|---|
| Japanese Rev 1 | `3efa91f18cc6cd012bc213ff421813c113df51e62f68180cc54c782f21616897` |
| Menus SFC | `36aea6edaaac177906630da023e1cbecc9a5b6eb53f21579c7dd816c83c2b3b5` |
| Menus IPS | `ec858f3dce703f5dda4f3ef7cf3a2ef0faa69be11789a648cf3e4a8ec8e7d872` |
