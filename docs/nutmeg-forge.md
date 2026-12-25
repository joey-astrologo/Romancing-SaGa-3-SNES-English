# Forge message study

[Paired gallery](../work/nutmeg-labels/final/index.html) · [Recorded evidence](../work/nutmeg-labels/final/results.json)

The private study uses [Nutmeg with compact shop stats](nutmeg-shop.md) as its control. It keeps the material label and empty stock wording separately selectable.

| Control or trial | SHA-256 |
|---|---|
| Nutmeg with shop overlay | `e72febeb4c41c0e6e66009a6f8221a7fd88aa4678046f2a2c16f0c32953f1d8e` |
| Steam wording only | `578eb351eec3b36bd460222fb18e973d005411a2e8a8551a97d638461f1813d3` |
| Also includes the empty stock proposal | `a811cdbef58d018ed194c17165608144b0062d24e2f19449838cd41ec1cab2da` |

## Source and context

Steam’s local `breath_shop_item` row 33, 武器屋０, matches all ten bytes of original catalog 32 after accounting for its one-based numbering. FD:FCE9 gives が必要 beneath the material name. Steam system 807 gives が必要です。 and **required.** The Falchion entry at FE:9DDA is `0C FF 0B 28`. A Falchion uses one Crescent Blade, and both item names match the local archive and Unity tables. The number at the right counts blades owned.

FD:FD1D gives ただいま準備中です when Buy opens on a catalog with no unlocked entries. The line means roughly “We’re getting ready.” The proposal **Preparing stock.** refers to this empty sale list. The Japanese phrases 準備中 and ただいま準備 have no matches after whitespace and Unicode normalization in the local 5,475 strings, 5,997 dialogue records and 18 text assets. A paraphrase elsewhere in the game remains possible. The [Steam-only trial](../work/nutmeg-labels/final/required/empty/1035.png) leaves this line intact.

## Guards and replay

The 48-pixel suffix uses 45 ink columns at 5A:E700–E7BF. The local C5:B214 hook calls 5A:E600, retaining the original allocation of three cells. It schedules a 192-byte secondary transfer at VRAM word 3310 when that queue is available. A busy queue keeps the native path. An initial primary-queue experiment was discarded because C5:F3EE skips the sprite refresh when the primary queue is in use. The C5:A8AF proposal calls 5A:E640 to copy the two-line message from 5A:E800–EA3F into the original nine-cell upload. The amount labels, Japanese sources, forge tables and shared menu code remain intact.

The Mesen fixture starts with a two-person save. It supplies catalog 32, a 5,000-aurum wallet, three Crescent Blades and either one or no unlocked weapon at the first menu dispatch. The game filters the list itself. Controller input opens and closes Buy, quotes one Falchion, cancels, then buys it. On the enabled route there are two blades, one Falchion and 3,000 aurums afterward. The empty route preserves the supplied funds and items.

Both trials match their control over 2,732 state frames, 20 settled snapshots and 22 transient frames, including VRAM, sprite and palette checks across the first appearance. The four material transfers add at most 2,340 master clocks during blanking and finish at scanline 232. The empty message preserves every measured brightness write. The tests cover this assisted catalog and these input schedules.

Run `python3 -B -m unittest tests.test_nutmeg_forge tests.test_nutmeg_shop` to recheck. For new captures use `from tools import nutmeg_forge as t`, then `t.replay(folder)` and `t.gallery(folder)` with a fresh directory. Apply `t.apply(t.base(),proposal=False)` for Steam only or `proposal=True` to include the proposed line.
