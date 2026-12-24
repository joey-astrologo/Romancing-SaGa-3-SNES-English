# Inventory recipient panel

[Paired screenshots](../work/item-target/index.html) · [Guarded build and checks](../tools/item_target.py) · [Item-only assembly](../asm/item_target.asm) · [Mesen observer](../tests/mesen/item_target.lua)

This private Pine experiment translates the right side of the inventory after selecting a usable item. It retains the existing party list on the left. The recorded parent is Pine `708ef7ec`. The isolated trial is `fac1c8db95722a5660cc8d0cc4718c2cd349953b9867a7a6b95be14761523c04`.

## Source and spacing

The title comes from the actor's byte at offset 2. The 28 Japanese records at FD:1C80 match their remaster title entries. Katarina's title 4 is Steam title 5, Loanne Noble. Bits 7 and 6 of byte 3 select the gender marker. The prototype uses the existing [Equipment panel](status-panel.md) with the [current point labels](digits-juniper.md). It uses compact marks for the gender value and four rows of numbers. The following local Steam system entries are checked in both source sets. The Japanese lookup ignores full-width spaces and the final colon.

| System records | Japanese | Steam | Equipment and trial |
| --- | --- | --- | --- |
| 150, 420 | 性別 | Gender: | Sex |
| 151–153, 421–423 | 男, 女, 不明 | Male, Female, ??? | M, F, ? |
| 154–155, 425–426 | HP, LP | HP:, LP: | HP, LP |
| 156, 427 | JP | MP: | MP |
| 157, 428 | WP | SP: | WP |
| 158–162, 429–433 | 腕力, 器用さ, 魔力, 素早さ, 体力 | STR:, DEX:, MAG:, SPD:, STA: | Strength, Dex, Magic, Agility, Stamina |
| 163–164, 434–435 | 物理防御, 魔法防御 | DEF:, MDF: | Phys DEF, Mag DEF |
| 165–166, 436–437 | 意志力, 魅力 | WIL:, CHA: | Will, Charm |

The Japanese target uses 技 and 術 next to the point counters. The corresponding Steam status rows use WP and JP in Japanese. English Steam uses **SP** for skill points. The existing Equipment panel uses **WP**, and the item-help prose still says SP. This difference is an editorial decision for later review across both panels.

The game loads the HP maximum from actor offset 16 hex and current/maximum pairs from 18–19, 1A–1B and 1C–1D. The first actor starts at 7E:F000 and the stride is 128 bytes. The test lowers current HP to 60 and verifies that the panel continues to show 145. It uses the existing [HP](digits-alder.md), [LP](digits-hazel.md), [WP](digits-rowan.md) and MP layouts on a 512-pixel-wide screen. Each figure uses the original numeral shape at ten-pixel intervals. The stock slashes and warning colors remain. Defense, individual stats and weapon levels retain native spacing and values.

## Transfer schedule

The rejected first experiment called the full English Equipment overlay after the initial Japanese draw. It added two ticks per opening and changed the observed random cursor after closing the menu.

The retained code changes only four target calls and their local setup. The two initial calls at C5:7844 and C5:7691 enter the new wrapper at 5D:F950 and 5D:F958 respectively. It retains the current choice, checks the title range and uses the original C5:D209 on an unsupported title. The stock call at C5:788E for a different recipient and the recovery calls at C5:777C use the existing direct redraw through C5:2E70. No shared menu reader is modified.

The clone at 5D:F460–F94B preserves short calls and return stubs at their existing low addresses. It selects the Equipment number path directly. The first transfer supplies 1,344 bytes of dynamic tiles to VRAM word 1000. The second supplies 1,728 bytes of permanent Bold labels to word 12A0 and stages the map in the original queue before the native defense calculations append their entries. The private wrapper and transfer code finish at 5D:F9B8. The 27 label cells and map occupy 5D:B000–B79E. The builder checks both areas against their original mirrors before editing. The output also updates both checksum headers.

## Scope of the checks

All four Mesen pairs use the normal opening input and an assisted bag. The second actor in the last two pairs is an artificial test record. These are diagnostic values, including 999 HP and 100 MP.

| Route | Result |
| --- | --- |
| Skill Salts | Cancel with B, reenter and use on Katarina. WP increases from 1 to 26. |
| Twig of Life | LP increases from 1 to 10 and WP from 1 to 26. |
| Recipient switch | Down changes the right side to Julian. Only Julian gains WP. The 13 sampled VRAM frames around the switch have complete Katarina tiles through frame 9433 and complete Julian tiles from 9434. |
| Barrier Stone | Two recipients regain their respective missing points, including Julian's LP 7→10, WP 1→26 and MP 10→100. One item is consumed. |

Each pair agrees on 2,641 samples of clock, RNG, menu, cursor, field position and item state and on all 79 sampled 1,280-byte party and bag records. The return to the room and eight-pixel walk also match. The checks cover 36 visible panel frames, 80 recovery refresh calls and full VRAM snapshots before, during and after use. No left-side map cells differ. Some sampled screenshots show different walking poses. The screenshot comparison omits the moving portrait rectangles. The hidden right-side map entries persist after returning to the menu, while the panel graphics are replaced.

Mesen screenshots can show an earlier animation step than the VRAM sample on the same frame. On Barrier Stone the second member can appear one update behind on a screenshot. For every frame from 9490 through 9676, the verifier decodes the Japanese tile numbers in the control and independently assembles the expected English tiles. All 187 samples match for LP, WP, MP, the warning palettes and the dynamic cells. The test checks the static labels once their transfer completes. Physical hardware, other menus, unsupported titles and other input schedules remain untested.

## Reproduce

Run `python3 -B -m unittest tests.test_item_target` for the seven tests. The recording check needs the local captures. To generate a fresh set on the pinned parent, use a new folder.

```python
from tools import item_target as target

base = (target.pine.ROOT / "test.sfc").read_bytes()
trial = target.apply(base)
root = target.r.WORK / "item-target-new"
target.replay(root, base, trial)
print(target.verify(root))
print(target.gallery(root))
```
