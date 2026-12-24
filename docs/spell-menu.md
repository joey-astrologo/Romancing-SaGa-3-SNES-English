# Opening party spells

Thomas has the only populated Spells row in Julian’s party after the first forest battle. The five other lists show the native empty slots. The trial translates **Squall** in blue and **Rain strikes all foes.** in the description panel. The spell’s icon, cursor and 1 JP cost retain their original positions.

The SFC uses skill 191 at FD:2F36. The remaster uses skill 192 for the same name, スコール. The SFC help index at FE:9582 selects slot 136 and points to 雨で敵全体を攻撃 at FD:6E68. The English help condenses the remaster wording to fit the original eight cells. Its target and effect agree with both sources. The rendered text uses 111 of the available 128 pixels.

## Implementation

`tools.spell_menu.edits(image)` returns four guarded changes to the Field build. Two three-byte calls at C5:D7A3 and C5:DDA0 enter the spell dispatcher in C5:2FD1–2FFF. That area contains two records and 33 bytes of code. It uses the existing bank, pointer and length check at C5:2F22. On a match the high-resolution menu reader at C5:FFA3 consumes the D7:F3A8–F50B table and Bold cells. On a miss the dispatcher restores the caller’s register and processor flags and continues through the Field skill readers. The preceding formation table ends at D7:F3A7. The next field menu layout begins at D7:F510.

The shared startup path, source spell records, cost, target and battle effects remain unchanged. Other spells, battle announcements, and text appearing in later parties are outside this check.

## Evidence

[Compare the local Mesen screenshots](../work/spell-menu.html). The standalone trial has SHA-256 `863b2c911b2cf1d8bc1d89981917a2b1be99e4f71c9238e58ee89d5c40b25b22`.

The control and trial boot separately with the same controller inputs. The replay visits all six lists, presses Down to wrap to Squall and presses A on the field screen. Selecting this combat spell in the field leaves Thomas at 6/6 JP. The replay also reopens Thomas’s Skills menu and displays Sweep with both lines of help. Ten screenshot pairs must match exactly outside the two edited fields. Additional checks cover both text masks, the cursor, the cost, all 1,024 party bytes at each sample, all six draw calls and their staging buffers. The verifier also compares Sweep’s three buffers directly with the control.

Run `python3 -B -m unittest discover -s tests -p test_spell_menu.py` for the source, placement, font, guard and replay tests. To rerun the paired capture, use a new output directory.

```python
from pathlib import Path
from tools import field_build, spell_menu

base = field_build.build()[1]
image = spell_menu.apply(base)
root = Path("work/spell-menu-replay")
spell_menu.replay(root, base, image)
print(spell_menu.verify(root, base, image))
spell_menu.gallery(root, Path("work/spell-menu.html"))
```
