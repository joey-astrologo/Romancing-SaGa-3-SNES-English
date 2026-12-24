# Sword, greatsword and axe Skills

The [local gallery](../work/tech-list.html) shows seven eight-slot fixtures. The player keeps their own equipped techniques in the playable build. The test script temporarily equips the listed skills on Khalid to check the text without needing to learn each technique in battle.

## Coverage

| Group | SFC IDs | New names | Previously translated |
| --- | --- | ---: | --- |
| Sword | 15–38 | 21 | Parry, Artful Slash, Demilune |
| Greatsword | 40–55 | 16 | |
| Axe | 56–70 | 14 | Tomahawk |

The English names come from exact Japanese name matches in the remaster data. SFC 39 remains unchanged because its Japanese name differs from the candidate and the remaster description is blank. The 36 newly covered techniques with native help have 59 short English lines, preserving the SFC breaks and available cells. The text adapts the SFC and remaster descriptions. Where they differ, the SFC effect takes priority. For example, Headsplitter retains the weakening effect described by the SFC. Sixteen skills have no SFC description, including Demilune. Their help panel stays empty. The replay also checks Sweep from the spear group.

This work covers the equipped Skills list. It does not change battle commands, attack announcements, learning, stats or damage.

## Renderer

The entry at EB:F30E now jumps to a 59-byte lookup at EB:F452. The original 338-byte reader is checked by digest before replacing that three-byte comparison. The lookup repeats the original comparison on the spell path. The records at EB:F9D0–FD3F use the existing [spell renderer](spell-list.md) and point to pre-rendered Bold strips. This takes 15,521 additional bytes, including the new lookup and records. No C5 patch is needed.

## What the checks cover

Two isolated cold boots open Julian's party menu and select Khalid. The script changes only equipped IDs at $F237–F23E after entering the character list. It opens Skills, selects each slot, wraps to the first slot and backs out before seeding the next group. The standalone trial on Relay and the combined Harbor build both passed 395 matching trace rows, 131 staging buffer checks and 63 paired screenshots. The verifier requires matching cursor selections, 128-byte Khalid records, original red or black name colors, Bold ink, help, costs and surrounding pixels. It permits three recorded frames of Khalid's walking animation.

**Siren Scream has a separate visual reference.** Forcing eight weapon-specific techniques into one page can leave the control showing the prior page's 9 WP in slot six and part of the prior icon. A diagnostic replay on the control swapped only slots four and five to Parry and Artful Slash, keeping Siren Scream in slot six. The icon and 4 WP then matched the trial pixel for pixel at all nine cursor positions. The verifier requires that clean result on the trial, including the two cursor overlap cases. It accepts either the specific stale or clean reference on the control. This comparison checks the menu under an artificial loadout. It does not establish that the player can normally equip that combination.

Run `python3 -B -m unittest discover -s tests -p test_tech_list.py` to check the 110 mask records, selector coverage, placement and parent guards. To reproduce the cold replay, use a new directory.

```python
from pathlib import Path
from tools import relay_build, tech_list

base = relay_build.build()[1]
image = tech_list.apply(base)
root = Path("work/tech-list-replay")
tech_list.replay(root, base, image)
print(tech_list.verify(root, base, image))
tech_list.gallery(root, Path("work/tech-list.html"))
```
