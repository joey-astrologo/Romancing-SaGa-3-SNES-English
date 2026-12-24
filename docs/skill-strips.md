# Sharing graphics in the Skills menu

The [Ridge](preview-ridge.md) cartridge draws equipped weapon techniques and spells from stored Bold lettering. Many labels use identical groups of pixels. This [separate trial](../tools/skill_strips.py) reuses those groups within the original 4 MiB image. It frees **21,679 bytes** spread across the previously allocated graphics regions. The largest remaining interval holds 3,176 bytes.

## Data layout

The builder reads all 378 records from the spell and weapon tables. It divides the graphics into eight-pixel columns, pads each to 14 rows and stores a single copy of each distinct column. Each field points to a list of three-byte addresses. Fields with identical lists can share them. The [reader](../asm/skill_strips.asm) occupies exactly the same 239 bytes as the former drawing loop at EB:F363. It saves and restores the source pointer and writes the same tile format used by the menus.

| Storage | Bytes |
| --- | ---: |
| Previous graphics | 50,006 |
| 1,211 distinct columns × 14 | 16,954 |
| 3,791 pointers across 357 lists × 3 | 11,373 |
| New graphics and pointers | 28,327 |
| Reclaimed | 21,679 |

The [decoder tests](../tests/test_ridge_checks.py) follow every pointer and compare all 378 reconstructed fields with the original masks. They check that both the lists and the columns fit inside previously owned regions and that the remaining space is filled with FF. The playable Ridge layout still owns those spans. Before adding new data, the build needs to record their new boundaries in the storage audit and IPS report.

## Menu comparison

The [Mesen report](../work/ridge2/strips/results.json) compares four cold starts on the trial against the corresponding Ridge recordings. The replay temporarily sets the selected party member’s techniques or spells. It checks every menu draw frame, staging buffer, character record and the selected menu screenshots. Exactly 25 of the 201 screens differed in the walking pose. Each matched a known control pose and all pixels outside the portrait matched. The comparison covers these menu pages, excluding the earlier battle captures used to navigate there.

| List | Draws | Screens |
| --- | ---: | ---: |
| Sword, greatsword and axe | 131 | 63 |
| Club, shortsword and Power Slash | 89 | 45 |
| Spear and bow | 102 | 45 |
| Six spell schools | 119 | 48 |
| Total | 441 | 201 |

Run `python3 -B -m tools.skill_strips` for fresh trial captures. Run `python3 -B -m tools.skill_strips --recheck work/ridge2/strips` to check the stored comparisons. The default Ridge reference is `work/ridge2`. Use `--reference` to select a fresh recording of the same build.

The trial image stays in temporary emulator folders. Before promoting it, run the full combined replay, including the ordinary Squall and Sweep route, the [room storage watch](tech-next.md#room-graphics-regression), character creation and save tests. Matching frame numbers in Mesen do not establish hardware timing.

## Vale layout

[Vale](preview-vale.md) uses the shared reader with a revised allocation. The original Ridge trial above remains reproducible. For production, use [vale_skills.compact](../tools/vale_skills.py) and [vale_build.compress](../tools/vale_build.py). The latter updates the span audit and verifies a fresh IPS against the original Japanese image.

The expanded watch on event 4C0 showed that the game reads 559 bytes at C6:66C0–68EE across frames 30 and 31, plus 32 bytes at FD:F060–F07F on frame 771. Both areas held menu lettering in Ridge. We have no confirmed visual defect from those startup reads. Vale restores the Japanese bytes and reserves the entire former allocation at FD:F060–F7FD as well as the first region. The combined [memory check](../tools/menu_watch.py) requires those exact reads, the known FC:F279 room read and no others in the watched ranges. This covers the tested route only.

| Reclaimed graphics space | Bytes |
| --- | ---: |
| Original saving | 21,679 |
| Reserved for startup | −2,509 |
| Available before new skills | 19,170 |
| New records, lists and columns | −3,777 |
| Remaining across the old graphics allocations | 15,393 |

The 101-byte dispatch routine for the new records uses a separate allocation. These counts exclude script space. The [combined tests](../tests/test_vale.py) compare the 378 older fields with Ridge and check that neither restored area can be allocated again.
