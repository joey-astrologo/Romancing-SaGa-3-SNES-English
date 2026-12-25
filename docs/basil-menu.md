# Events journal row numbers

[Before and after](../work/basil-menu/index.html) · [Recorded measurements](../work/basil-menu/checks.json) · [Overlay and checks](../tools/basil_menu.py) · [Assembly](../asm/basil_menu.asm) · [Tests](../tests/test_basil_menu.py)

The F03 Events menu has a two-cell number column at the left of its six rows. The [approved 10-pixel pitch](../work/birch-number-spacing.html) now applies to this column in the private Basil comparison. The rightmost numeral stays aligned whether a row has one or two digits. The left-hand tens position stays blank for 1–9. The line positions, title, objective text, colors, continuation mark, scroll controls and conditions are unchanged. The [wording study](dogwood-journal.md) remains separate.

The [ordinary opening](../work/basil-menu/trial/normal/8520.png) uses Katarina and shows one active objective. The game numbers all six rows, including the empty ones. The [two-digit view](../work/basil-menu/trial/many/9240.png) uses a temporary progress fixture, restored as soon as the original selector has built its list. These 18 entries demonstrate the renderer. Their simultaneous availability in ordinary play is unproven.

The standalone control is Saffron timed A `20b79fbe3bdb5ad5bb637c4f465c685d9175e5f9841a981a0932dfbc2a43b7af`. The trial SHA-256 is `d608eb317db820bb98d76092aba2ac878fe51843dbd6a3638ebe360a81e73815`.

## Arrangement and restoration

C5:7C40 still calls the stock C5:CBA8 formatter with x cell 3, two columns and the native one-based number. The new call at C5:7C49 backs up the 11-byte map packet and substitutes only the digit tile references. The original glyphs are centered in ten pixels, using the two eight-pixel masks starting at x56 and x66 in a 512-pixel picture. This shifts the usual tens ink five pixels right and units one pixel left. The narrower 7 receives one more pixel of centering. The selector has 41 condition records, so four possible nonzero tens masks and ten units masks cover its entire range. A separate test checks each number 1–41 against the original glyphs. This bound includes the four unused records protected by the [selector fix](sycamore-events.md).

The [Equipment heading graphics](saffron-menu.md) were present and unused in all measured journal visits. C5:7ABE borrows the first 14 cells of that region while the Events panel is open. C5:7B27 restores the original graphics and all six native map packets. Each graphics transfer contains 896 bytes. The numbers are independent of the title graphics, including when the native row has no objective. The shared formatter, interrupt, selector and Japanese title records are unchanged.

| Address | Purpose |
| --- | --- |
| 65:E300–E3AC | Local entry, exit and number code within a checked 256-byte area |
| 65:E600–E97F | Four tens and ten units masks |
| 65:EC00–EF7F | Original heading graphics for exit |
| 7E:372C–3AAB | Existing secondary transfer buffer |
| 7E:3AAC–3AED, 3AF0–3AF1 | Six original map records and the next write position in the same buffer |
| VRAM bytes 4320–469F | Borrowed heading cells, restored on exit |

The builder requires the expected code, selector, objective data, heading graphics and unused mirror contents. It rejects direct reference patterns into the three new ROM regions. The four power-on captures watch 65:E000–EFFF. They show exactly the two expected 896-byte reads per visit and no reads in the original captures. The tested secondary queue was idle at both entry and exit. An indirect reader or a busy queue on an unobserved menu path remains possible.

## Paired Mesen recordings

The [power-on driver](../tests/mesen/basil_menu.lua) uses the same original conditions and controller routes as the earlier studies. The [saved-game driver](../tests/mesen/basil_menu_join.lua) starts from the real two-person Myules save after Souffle joins. No RAM substitutions are made on those two routes.

| Route | Evidence |
| --- | --- |
| normal | Ordinary journal entry and return from a new game |
| blue | Assisted upper-bound objective, preserving the blue text |
| many | Eighteen assisted rows, scrolling to 13–18, another Down at the end, then Up to 12–17 |
| back | Assisted scroll to 10–15, then ten Up presses 18 frames apart back to 1–6 |
| before | Open Events first, then Equipment, Skills and Spells |
| after | View Equipment, Skills and Spells, then open and close Events twice |

All six pairs matched across 12,046 game-state samples, 240 formatted rows and 172 party, item and progress snapshots. The 350 full VRAM samples include 258 with complete sprite and palette memories. The expected image comes from the control, with the precise graphics and row references substituted while active. Complete video memory returns to its control contents after exit. Both Myules routes preserve the original battery and all existing transfers. All 61 settled screen checks compare the whole image against the predicted digit ink. During rapid upward scrolling, tick 9240 is mid-redraw. Its complete video state is checked, while the screenshot comparison resumes at 9300.

Across 17,896 display-control writes, the only changed scanlines are inside vertical blank. The display resumes on line 240 instead of 234 when opening Events, and 241 instead of 229 on exit. All blanking transitions, rows, player inputs and exits retain their frames. Timing within a frame does differ. These tests cover Mesen. Physical hardware and other cores have no new coverage from this trial.

## Reproduction

Running `python3 -B -m unittest discover -s tests -p 'test_basil_menu.py'` checks the original control, collision rejection, all 41 masks and the paired evidence when local recordings are available. For a new trial, choose an unused output directory.

```python
from tools import basil_menu as m
control = m.base()
image = m.apply(control)
path = m.ROOT / "repeat"
m.replay(path, control, image)
report = m.gallery(path, control, image)
```

For an existing pair use `m.verify(path, control, image)`. A combined control must contain every layer of the trial except this one. The verifier recomputes the entire cartridge from that control.

## Combined Basil

The [combined gallery](../work/basil/synced/journal/index.html) and [measurements](../work/basil/synced/journal/checks.json) compare the synchronized cartridge `7207fcf8` with the otherwise identical control `34329290`. The six routes have the same counts as the standalone journal study. Both sets of controller traces and all captured video-memory, party, inventory and save data agree byte for byte with the corresponding standalone sides.

One run of Events before Equipment delivered three callbacks after Mesen’s explicit stop at 3360. This [first trace](../work/basil/synced/journal/after-stop/before/trace.tsv) is kept separately. A new recording ended at the exact stop, with identical traces through that tick and identical VRAM and save data. The regression checks the precise three-line suffix and retains the original strict stop condition.

The [Formation verifier](../tools/sequoia_formations.py) accepts this combined digest by explicit request. It still checks the full original Formation evidence, including the earlier two-character repair. The eight routes cover 22,888 states, with assisted party sizes and extra unlocked formations clearly distinguished in the [earlier study](redwood-formations.md). The routes through Equipment and directly to Skills add 5,362 states and 92 full VRAM samples. Both expected Equipment graphics uploads are still present and the Formation heading remains English at the [list](../work/basil/synced/formation/skills/equipment/after/2940.png) and [return](../work/basil/synced/formation/skills/equipment/after/3120.png). The original Saffron opt-in remains restricted to Saffron.

```python
from tools import basil, basil_menu, sequoia_formations
root = basil.FINAL
image = basil.read(root)
journal = basil_menu.verify(root / "journal", (root / "no_menu.sfc").read_bytes(), image)
formations = sequoia_formations.verify(root / "formation", image, compact=True, basil=True)
```
