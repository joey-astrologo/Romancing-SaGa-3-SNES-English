# Club and shortsword Skills

Summit adds 36 equipped technique names to [Harbor](tech-list.md). SFC IDs 73–92 cover 20 club entries and 93–107 cover 15 shortsword entries. The remaining entry is Power Slash. Twenty-two of these 36 slots have native help. The 39 English lines keep their original cell limits and line breaks. The other fourteen stay blank. These changes apply to Skills. They leave attack announcements, commands, learning and damage alone.

Three name matches need more than a direct comparison against the Japanese remaster.

| SFC ID | Evidence | Display |
| --- | --- | --- |
| 39 | The SFC spells きょうりょくけんげき in kana. Remaster 40 writes the same reading as （強力剣撃） between the Star Stream and Blunt Strike entries. The remaster has blank help. | (Power Slash) |
| 87 | There is no matching remaster entry at 88. The ten-byte name record is identical to SFC 105, ウェアバスター. Only the name is shared. | Hunter's Fury |
| 89 | The undecoded first glyph in the extracted record is visible as 居 on the original screen. The SFC writes 居合抜き and remaster 90 writes 居合い抜き. | Quick Draw |

The extension checks all 59 bytes of the Harbor reader before redirecting its first comparison to EB:F48D. After checking ID 39 and the new ranges, the other path repeats the original comparison and resumes at EB:F455. The new 600-byte table at EB:FD40 uses the [spell renderer](spell-list.md). Code, table and strips use 10,580 bytes of additional ROM. The category heading inside the selected list stays Japanese. A trial pointing it at preloaded English tiles produced stray pixels, so the C5 heading code remains unchanged.

## Reproduce the checks

Run `python3 -B -m unittest discover -s tests -p test_tech_more.py`. The tests rebuild the standalone ROM, decode all 75 records, compare each pixel with Bold and exercise the storage and parent checks. For a cold Mesen comparison, use a new output folder.

```python
from pathlib import Path
from tools import harbor_build, tech_more

base = harbor_build.build()[1]
trial = tech_more.apply(base)
root = Path("work/tech-more-replay")
tech_more.replay(root, base, trial)
print(tech_more.verify(root, base, trial))
tech_more.gallery(root, Path("work/tech-more.html"))
```

Each boot navigates to Khalid's Skills and replaces only the eight equipped technique IDs in the replay's RAM before entering each page. This includes unusual weapon combinations and does not establish normal availability. The test compares the page transitions, selected IDs, cursor wrap, Khalid's record, remaining WP, staging writes, original name colors, expected Bold ink and surrounding pixels. The walking sprite can use three previously measured poses.

The first assisted page shows a mark before Power Slash's 4 WP on both images. On the fifth page the Japanese control can leave the previous 5 WP and icon in slot three. A second control with equipped IDs 15, 17, 106, 110, 15, 16, 17, 110 confirmed Medicate's icon and 2 WP. For that slot the verifier accepts only the observed clean or stale control pixels and requires the clean English redraw, including both cursor overlaps.
