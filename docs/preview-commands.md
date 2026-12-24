# Commands preview

The newer [Names preview](preview-names.md) includes these changes and adds English name entry, battle headers, Tomahawk help and another camp line.

[Commands ROM](../build/latest-build/RS3-English-Commands.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Commands.ips) · [First battle](../work/battle-techniques.html) · [Equipment stats](../work/item-stats.html) · [War camp](../work/camp-trial-review.html)

Choose **RS3-English-Commands.sfc** from `build/latest-build`. It includes the [Menus preview](preview-menus.md) plus four techniques, Hunting Bow, English item stats and one additional camp speech. To patch instead, apply the Commands IPS once to clean, headerless Japanese Rev 1. Keep a separate save. The earlier builds remain in place.

To type a custom name in English, use the [separate keyboard trial](name-entry.md). That cartridge is based on Menus and tests proportional names in dialogue. Commands keeps the Japanese keyboard.

## Where to look

- In [Julian’s opening](playtest.md#fastest-way-to-see-english), watch the first battle. Move through the weapons to see Parry, Artful Slash, Demilune, Tomahawk and Hunting Bow. The technique name in the spoken attack bubble and the help window still use Japanese. See the [panel measurements](battle-techniques.md).
- With Katarina, press Select after the bedroom scene. Press A twice, pausing between presses. Check the two defense totals on the left and the active weapon’s attack power on the lower right. Other item details appear as the glove moves. Some abilities and descriptions remain Japanese.
- At the war camp, the new English line appears after Khalid agrees to serve for pay. Julian and Khalid reach the camp through the woods and Garuda. Mikhail reaches it early in his own opening. The speech and the original live name on the following page are covered in the [camp notes](camp-trial.md).

## Item stats

The [gallery](../work/item-stats.html) shows how the equipment and item panels reuse the original positions. The same labels appear on the buy list and sale offer. The remaster provides the underlying terms in system entries 455–458, 490–494 and 794–805. This layout uses compact labels to fit the SFC cells and retain the game's numeric alignment.

| Label | Meaning |
|---|---|
| Wpn ATK | Weapon attack power |
| Skill | Weapon-specific ability |
| Phys DEF, Mag DEF | Physical and magic defense |
| Ailm DEF | Ailment protection |
| DEF, Evade | Shield defense and evasion chance. Evade can also replace a defense value. |
| Blocks | Damage types covered by the shield |
| Sl, Bl, Pi, Sh | Slash, blunt, pierce and shot |
| Ht, Cl, Lt, St | Heat, cold, lightning and status |
| KO, Stone, Para, Sleep | Incapacitation, petrification, paralysis and sleep |
| Blind, Mind, Ps, Stun | Blindness, mental effects, poison and stun |

The [stat code](../asm/item_stats.asm) uses six menu call sites in bank C5. The [tile builder](../tools/item_stats.py) reuses the existing shop reader and the same Bold shapes. The 24-cell lists at FD:FA23 and FD:FC6D have separate Remove and Discard text, which remains Japanese. The two tables share the same stat indices. Some shield values use only the first two cells of the three-cell evasion label. The entire English word fits in those 32 pixels. An earlier version lost the final letter on items 87–95.

The [inventory test](../tests/mesen/item_stats.lua) supplies eight stacks at a time and selects every row by controller. It checks the 255 nonempty IDs and repeats item 0 once. **216 items** display one or more of the translated stat fields. Many consumables instead show a description. The checker identifies the original Japanese glyphs on each screen, matches the new labels to independent Bold masks and checks the remaining pixels. Animated portrait and cursor differences are limited to reviewed phases. The sweep reaches six of eight ailment labels. Stone and Para have offline tile checks only. Equipment, replacement and the initial inventory add three screens for 259 pairs. Shop tests add 16 more pairs with balance, quantity and cancellation checks.

## Testing and scope

Run the [regression setup](regression.md#run-locally), then

```sh
python3 -m unittest discover -s tests -v
python3 -m tools.command_preview --jobs 6 --preview
```

The second command builds from pristine local inputs, prints its working directory and exports only after verification. To repeat verification without new emulator sessions, use `python3 -m tools.command_preview --recheck "<run directory>"`. The [checker](../tools/command_preview.py) covers 49 scripted dialogue routes, the 99 passages beyond the pilot, 14 map windows, three moving battle labels, two assisted boss victories, the field routes, 39 libretro pairs, nine Mesen opening pairs and 36 slot-one save sessions. The first run reused unchanged control captures from Menus for the earlier pilot and Japanese comparisons. The new cartridge ran each route afresh.

This is a partial translation. Other loadouts, routes, optional encounters, save slots and physical hardware still need coverage.

| File | SHA-256 |
|---|---|
| Commands SFC | `473f60784d08cef117f89546904ed2d9de904650d4ff83d295c2e4fd0bd41b5f` |
| Commands IPS | `dd7a61c0faf5a1259c8e5fc4361af8e9a7cbc6829c8d5084b0a40897c5dfee41` |
