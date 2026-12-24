# Yew spell inventory

[All 42 spell rows](../work/yew-spells/index.html) · [Raw measurements](../work/yew-spells/report.json)

The unmodified private Yew image `f98767d2510cf071ef2e0f91800794ebf22fa073b79fd8ddf8cc0aac07d1e05c` has 42 English field-menu spell names. Their ten-byte Japanese records, slots AA–D3, matched the local Steam Japanese text and the English labels matched the corresponding Steam names. All 42 fit the 160-pixel field allocation. Five commands and announcements already appeared in English in Thomas’s opening position. This inventory makes no ROM changes.

## Two runs per spell

Mesen starts from [Yew’s own Thomas checkpoint](../work/yew/actions/trial/start.mss) at 10400. The original-stats run uses normal input for Squall and replaces only the temporary spell-list entry at 7E:14E2 for the other 41. All 42 commands appeared. Twenty reached the announcement, 11 battles ended before the cast, and 11 spells were dim and uncast at the 12400 cutoff. Those dim names used gray values 156 and 8 in place of 222 and 24. Nine Japanese labels still had bright pixels in the neighboring left border at x30–31.

The second run sets Thomas’s battle MP to 99/99 and both enemies’ battle HP to 999/999 before the first command. All 42 reached the real speech draw and punctuation. The observer changes no field record or ability rules. Both sets of staging bytes agree on every command and every cast observed in both runs. This establishes the observed display paths. It does not establish natural acquisition, later party slots or outcomes with normal stats. Hasten Time spent all six MP in one run and all 99 in the other.

## Rendering plan

| Group | Count | Evidence |
| --- | ---: | --- |
| Existing English | 5 | Wind Dart, Air Slash, Squall, Water of Life and Libation |
| Existing strip dimensions | 6 | Feather Seal, Tremor, Stoneskin, Hasten Time, Shadow Bolt and Lunar Light fit the Wind Dart or Libation transfer spans |
| Different strips | 23 | Both names fit their windows, but a different tile span is needed |
| Short command path | 2 | Snooze and Corona fit three-cell commands. The current four-cell minimum skips their command hook |
| Wider command | 6 | The present reserved last tile leaves insufficient space |

The 42 direct CPU traces reached FF:E61B. Thirty-six entered 5B:5800. The six shorter commands skipped it. Forty-one announcements reached 5B:5900. Water of Life finishes earlier in 5B:53E0. Ten spells enter that earlier check. The old seven-cell speech strip ends at x223, while Binding Thorns, Gilded Touch, Heat Wave and Soul Freeze each paint a pixel at x224. Their full replacements must clear the next tile too.

| Needs a wider command | Present cells | Minimum cells | Outlined width |
| --- | ---: | ---: | ---: |
| Dragon's Descent | 4 | 7 | 94 px |
| Hypergravity | 3 | 5 | 69 px |
| Ray of Hope | 3 | 5 | 66 px |
| Parhelion | 2 | 4 | 50 px |
| Lunar Mirror | 4 | 5 | 68 px |
| Glamor Glow | 3 | 5 | 66 px |

The minimums use the current 16-pixel command cells and preserve the rightmost eight pixels. Speech width uses the first complete background tile through the observed exclamation mark, with three clear columns reserved. The same six exceed that speech budget. Parhelion and Lunar Mirror may fit by moving the mark right one step inside their existing frames. These are geometric estimates. Cartridge timing remains to be tested.

## Recheck

Run `python3 -B -m unittest tests.test_yew_spells`. Call `tools.yew_spells.audit()` for the pinned traces, buffers and screen checks. To reproduce the private gallery from scratch, pass a fresh subdirectory to `capture(folder, workers=2)`, then `gallery(folder)` in the same module. The HTML includes 146 screenshot links and both trace files for each row.
