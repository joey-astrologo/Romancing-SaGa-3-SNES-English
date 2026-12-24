# Martial arts and wards in Skills

Vale adds 49 English names to the equipped Skills menu. The 15 SFC descriptions keep their native line breaks and fit in 29 lines of Bold. The remaining 34 slots still clear the help panel. The game continues to use its existing equipment, WP, learning and battle logic.

| SFC IDs | Group | New names | SFC descriptions |
| --- | --- | ---: | ---: |
| 148–149 | Everfrost Crystal and Folk Song | 2 | 0 |
| 150–165 | Martial arts | 16 | 15 |
| 167–168 | Shield Bash and Julian Block | 2 | 0 |
| 220–248 | Wards | 29 | 0 |

The SFC and remaster Japanese names agree exactly for 47 entries. SFC 148 adds two exclamation marks to 永久氷晶. Remaster 149 supplies **Everfrost Crystal**. The SFC extraction reads 逆ー本 at 159, with a horizontal stroke where remaster 160 writes 逆一本. Both descriptions refer to slamming a target into the ground. The menu uses **Reverse Slam**.

SFC 166 and 169 are marked みてい. Slot 249 reads みきりえふく, part of a sequence of placeholder names. The adjacent remaster correspondence to Sphinx's Riddle is insufficient to identify that slot. These entries remain unchanged. Slots 212–215 belong to a separate group after the spells and are outside this pass.

Across the equipped Skills and Spells menus, the lookup tables now cover 176 skills and 42 spells. All 145 IDs with native help in the SFC map have English descriptions, spanning 183 technique lines and 69 spell lines. This count concerns these menus only. It does not imply that all names appear in English during battle.

## Rendering and storage

The new lookup guards all 91 bytes of the [Ridge reader](tech-next.md) before redirecting its first comparison at EB:0774. The 101-byte routine at EB:FF98 checks both name ranges and the martial help range, then validates the source pointer and number of cells. Other ranges continue into the old lookup. An absent record uses the original fallback.

The table at FD:D930 holds 78 eight-byte records. The shared renderer follows a list of 24-bit pointers per line. Each pointer identifies one eight-pixel column stored in fourteen bytes. Only 62 new lists and 93 new columns were needed. The records, lists and columns occupy 3,777 bytes in reclaimed space.

## Verification

Run `python3 -B -m unittest discover -s tests -p test_tech_final.py`. The tests reconstruct the compressed parent and standalone trial, decode all 78 records, check every Bold pixel and reject changed source data, reader code or occupied storage.

To capture the standalone pair, use a fresh output directory.

```python
from pathlib import Path
from tools import ridge_build, tech_final, vale_skills

base = vale_skills.compact(ridge_build.build()[1])[0]
trial = vale_skills.apply(base)
root = Path("work/tech-final-replay")
tech_final.replay(root, base, trial)
print(tech_final.verify(root, base, trial))
tech_final.gallery(root, Path("work/tech-final.html"))
```

The Mesen fixture starts from two cold boots. It changes only Khalid's equipped skill IDs in test RAM, walks seven pages of eight selections and wraps the cursor once per page. This covers seven earlier skills as controls. It does not establish that those combinations can be learned or equipped during normal play. The forced Everfrost Crystal row has an extra mark beside 4 WP on both sides, like the [Power Slash diagnostic](tech-more.md).

The verifier compares 329 trace rows including draw timing, 98 staging writes and 63 pairs of screenshots. It checks all 128 bytes of Khalid's record, source pointers, help, red or black name colors, exact ink, cursor, icons and WP. Outside translated text it allows only three measured poses of Khalid's walking sprite.
