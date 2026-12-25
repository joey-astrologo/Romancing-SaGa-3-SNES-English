# Tatyana's aliases in the menu

[Party, status, Equipment, Skills and Spells](../work/hemlock-aliases/index.html) · [Measurements](../work/hemlock-aliases/results.json) · [Skills label repair](hemlock-categories.md)

After the [third encounter](myules-third.md) in Myules, the game keeps Tatyana's choice as a name ID at 7E:F080 in this two-member party. Her appearance remains 12 in hex. Each save stores the same ID in its party record. Changing the script alone leaves the roster and Equipment in Japanese.

The eight spellings follow the existing Steam lookup. The widths below use the same proportional Bold measurements as the other English names.

| ID | Name | Width |
|---|---|---:|
| 33 | Sherbert | 47 px |
| 34 | Mille Feuille | 63 px |
| 35 | Candy | 33 px |
| 36 | Crepe | 32 px |
| 37 | Souffle | 39 px |
| 38 | Bavarois | 47 px |
| 39 | Eclair | 31 px |
| 40 | Tarte | 31 px |

## Two isolated layers

The [first layer](../tools/hemlock_aliases.py) changes the Japanese fallback at C5:2A89 for eight-byte FD records at 1588–15C0 inclusive, aligned on eight-byte boundaries. Its JSR uses five spare bytes at C5:2A95. The [reader](../asm/hemlock_aliases.asm) at 5D:9000 and the 512-byte packets at 5D:9200–A1FF replace a checked mirror. C5:DA27 draws the roster. C5:DABA draws the active name above Equipment, Skills and Spells. The status beside the roster uses the existing entry. On the recorded route the formation command shows the two sprites and formation choices with no additional party names. The formation names themselves remain Japanese. No change touches the lead name lookup, random draw, original Japanese text, save records or battle names.

The eight masks have identical transfer lengths. An initial run reached the first brightness write seven scanlines early, moving from line 60 clock 144 to line 53 clock 290. With seven memory refresh periods removed, the difference was 9,122 master clocks. The fixed reader uses a 252-iteration count and a direct-page BIT to account for this. The paired check compares all brightness values, frames and scanlines, without claiming every horizontal clock matches.

The [second layer](../tools/hemlock_alias_digits.py) uses existing ten-pixel party figures for the same IDs, as long as the slot is a companion. It redirects the branch at 5E:7057 to the 32 spare bytes at 5E:709A–70B9 in the existing party renderer. The [check](../asm/hemlock_alias_digits.asm) preserves the protagonist, legacy name, HP and party size limits. Only the initial mapping call from 5E:710A needs the timing compensation. Without it the initial fade began fifteen lines early. The settled measurement was line 60 clock 142 on entry and line 70 clock 42 on return, each two clocks earlier than the control. The 128-byte number area is clear in all eight masks. For this save the comparison checks HP 65 and LP 10, preserving the position of every letter. The two inactive map copies at 8A4E and 924E still hold the new numbers after closing the menu. The active map is replaced.

## Checks

The [Mesen replay](../tests/mesen/hemlock_aliases.lua) uses a fresh boot for each of three images and ten cases. It reloads the eight actual save files, including the naturally recruited Souffle. The other seven saves come from assisted rolls. Two boundary cases start from Souffle and change only the second member's name ID in temporary work RAM to 32 or 41 after loading. They follow the original renderer, keep the Japanese characters and preserve stock number placement. Save memory is unchanged throughout every replay.

For each of the two layers and every case, the verifier compares 2,681 state samples, 4,952 brightness writes by frame and line, six alias calls, 46 full VRAM and party captures, and ten screenshots. The expected pixels come from the stock glyphs and the approved font. Mesen may sample different animation poses. A still must agree at a common frame within three frames of the requested one outside the explicitly checked ink or digit area. The report lists the chosen offsets. Gameplay and VRAM comparisons use the precise recorded frames. The initial menu and the first exit to the field are covered. Unobserved menu paths and unusual party positions are outside the replay.

## Reproduction

The source is the private third encounter image `f66b76e6`. The names layer produces `fb20a240`, and the optional digits produce `0fe5f350`. Use a new directory for a fresh replay.

```python
from tools import hemlock_aliases as t, hemlock_alias_digits as d

root = t.ROOT / 'repeat'
base = t.CART.read_bytes()
names = t.apply(base)
t.replay(root / 'matrix', base, names)
d.replay(root / 'compact', names, d.apply(names))
d.gallery(root)
```

The archived checks run with `python3 -B -m unittest tests.test_hemlock_aliases`.
