# Settings and high-resolution number coverage

[Settings comparisons](../work/cinnamon-menus/strict/index.html) · [Recorded results and review IDs](../work/cinnamon-menus/strict/results.json) · [Builder and checks](../tools/cinnamon_menus.py) · [Mesen route](../tests/mesen/cinnamon_settings.lua)

## Number review on corrected Cinnamon

The [original review](../work/birch-number-review.json) lists 62 entries. Nineteen use a 256-pixel screen and business is deferred. Of the 42 high-resolution entries, 34 have compact rendering, seven belong to separate pending studies, and one concerns a test fixture. The audit checks 31 representative code locations, the roster masks and the shop price and digit tables in both images. The linked emulator evidence comes from each feature's tests. Only Settings and the transitions below received new live recordings here.

| Entries | Count | Evidence and scope |
| --- | ---: | --- |
| C01–04 | 13 | [Roster](digits-spruce.md), [setup ages](sycamore-age.md), [portrait](sycamore-portrait.md) and [right-hand profile](sycamore-profile.md). |
| F01–02 | 11 | [Party](ash.md), [alias points](hemlock-aliases.md), [Funds](sycamore-digits.md) and [Equipment actor selector](larch-menus.md). |
| F03 | 1 | [Journal numbers](sycamore-events.md) still use 16 pixels. Their layout and the [objective title study](dogwood-journal.md) stay separate. |
| F05–06 | 2 | [Skill costs](larch-costs.md) use compact figures. The [extra mark](skill-linden.md) is a separate effect in the assisted fixture. [Spell costs and levels](larch-levels.md) have their own checks. |
| S01–03 | 9 | [Save and Load](sycamore-saves.md) include padded minutes. [Legacy long names](laurel-time.md) retain the earlier fallback. |
| E01–03 | 6 | [Equipment details](chestnut-equipment.md) still await sign placement. Both alternatives remain separate. |

The original 42 do not cover every field. [Shop prices, stock, quantities, wallet and totals](shop-digits.md), [selling pages](shop-join.md) and [Inventory counts](stack-digits.md) have separate evidence. The [shop item preview](../work/shop-digits/paired/trial/buy/list.png) still shows the original spacing in the lower-left Wpn ATK value of 14. Its shared C5:6BC0 formatter site remains original on Cinnamon. A shop-only change needs independent buy and sell comparisons and protection for Equipment and Inventory users. The [Formation screen](redwood-formations.md) itself is 256 pixels wide. The field-menu Settings command was in English, but its high-resolution panel was still Japanese.

## Original game and Steam

The [Cinnamon control](../work/cinnamon-menus/strict/restore/base/1380.png) has two options. Steam system record 730 maps the identical 環境設定 heading to **Settings**. The original options differ from those in the remaster. These are translations of the original Japanese controls, without introducing remaster features.

| Native labels | English in the trial | Evidence |
| --- | --- | --- |
| サウンド · ステレオ · モノラル | Sound · Stereo · Mono | The option toggles 7E:F545 and sends command F3 to the original sound driver. |
| メニューカーソルスピード · 普通 · 速い | Menu Cursor Speed · Normal · Fast | The option toggles 7E:F544. Steam system 743 and 742 use Normal and Fast for a different setting. |

## Implementation

The private trial starts from corrected Cinnamon `e245e2ff` and produces `1568f45e11976b69d468bf2e2ca44f546431d0918e80702f332a9236e27bd4a9`. Its [copy routine](../asm/cinnamon_settings.asm) occupies 5A:D000–D02B and its two 1,024-byte graphics packets use 5A:D400–DBFF in a checked mirror. C5:7D3D and C5:7D5F are local to Settings. The existing primary queue, VRAM addresses, palette, number of cells and wait calls remain in place. The compatible Formation check now validates each occupied range, leaving adjacent mirror bytes available.

Normal needs 37 pixels in Bold. The Japanese choice used 32. Mono fits in two cells, so two of its original four cells go to Normal. The label positions remain centered at x208 and x304 in the 512-pixel view. The [original hand position](../work/cinnamon-menus/initial/restore/trial/1620.png) touched the first letter. The [final hand](../work/cinnamon-menus/strict/restore/trial/1620.png) moves left eight hardware pixels on the lower row, matching the sound choices. Only the cursor graphic moves. The option logic and input handling stay intact.

## Controller evidence

All three pairs start from the same Katarina and Souffle save. One changes both choices and restores them, another retains Mono and Fast, and both reopen Settings. A third enters Equipment immediately afterward and then returns to the field. The retained choice check covers the session. No save write or reboot with new settings was attempted.

* The 8,043 gameplay samples and both option bytes agree frame by frame. All 23 redraws preserve their map packet lengths. The CPU copy ends up to 19,354 master clocks sooner during menu setup. The original wait points preserve the refresh frames. Of 15,276 brightness writes, 18 moved horizontally by up to 14 master clocks with unchanged values, scanlines and frames.
* The checks rebuild the expected VRAM on 138 paired samples, compare 135 complete sprite and palette snapshots, and check 161 visible Bold labels with their blue or black state. Settings art remains in unused tiles on return to the menu. The next Equipment upload replaces it completely by frame 2820. On the direct exits part remains at 3060 and the full VRAM images match again by 3120.
* The party snapshots and initial and final save data agree. These tests do not measure physical hardware behavior or the audio output of either channel mode.

Run `python3 -B -m unittest tests.test_cinnamon_menus tests.test_sequoia_formations` to recheck. To repeat the three pairs use `base = t.source()`, `image = t.apply(base)`, `t.replay(folder, base, image)` and `t.verify(folder, base, image)` from `tools.cinnamon_menus`. For a later combination apply `t.edits(t.source())` to the matching spans and pass both combined images to the same replay and verification functions.
