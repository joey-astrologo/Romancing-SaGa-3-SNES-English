# Yew combat action comparison

[Five spell comparisons](../work/yew/actions/index.html) · [Local report](../work/yew/actions/report.json) · [Original three-command experiment](ash-actions.md)

The joined Yew cartridge includes English battle items and compact attributes. To isolate the three new spells, the test rebuilds Yew, checks the complete cartridge against `work/yew/trial/test.sfc`, and undoes only the three [action edits](../tools/ash_actions.py). Restoring the edits must reproduce the complete Yew image. The item and attribute changes stay active in both recordings.

| Image | SHA-256 |
| --- | --- |
| Control with the three newest action edits reversed | `0b47da61ffa7455eefa2486ad84fd3aaec9229a214c3601f0da8691d8242534a` |
| Joined Yew | `f98767d2510cf071ef2e0f91800794ebf22fa073b79fd8ddf8cc0aac07d1e05c` |

Each cartridge boots into Thomas’s first turn using ordinary controller input for **Squall**. Four branches use that cartridge’s own checkpoint and substitute a single temporary spell-list entry at frame 10516. **Water of Life** checks the earlier translation. **Wind Dart**, **Air Slash** and **Libation** check their English commands, announcements and MP use. These assisted recordings establish the observed position and timing. They do not establish natural acquisition or healing magnitude.

All 14,000 paired battle samples matched. Wind Dart and Air Slash used one MP each, with victory read at 11946. Libation used three MP, with victory read at 12275. The name masks preserve the three-pixel gap before the native exclamation mark.

## Backdrop variation

The two earlier commands have matching text, costs, borders and 12 KiB staged command and speech data. The paired screenshots show different animation poses behind the command. Both Squall frames match prior complete captures. For Water of Life, the forest below the menu corresponds to two poses also seen in the earlier spell experiment. The speech frames match in full. The Yew checks accept only the two measured complete screen hashes per command. A one-bit change to a background pixel fails the guard.

## Recheck

Use `python3 -B -m unittest tests.test_yew_actions tests.test_ash_actions`. The paired tests require the private images and captures. Offline validation uses the following calls.

```python
from tools import ash_actions as a, yew

base, image = a.yew_pair()
root = yew.ROOT / "actions"
print(a.verify(root, base, image, yew=True))
```

To recapture in a fresh folder, use `a.replay(folder, base, image, yew=True)` followed by `a.gallery(folder, base, image, yew=True)`.
