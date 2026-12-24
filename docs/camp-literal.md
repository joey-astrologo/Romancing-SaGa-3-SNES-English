# Exact Steam departures · Events 855–857

[See all three conversations and four edited names](../work/camp-literal/index.html) · [Mesen report](../work/camp-literal/2e415463/results.json) · [Builder](../tools/camp_literal.py) · [Name dispatch](../asm/camp_literal.asm) · [Tests](../tests/test_camp_literal.py)

This 8 MiB experiment restores six complete English messages from the remaster after [Juniper’s war council](camp-juniper.md). The input image is `34d07bcb…`. The output is `2e4154634940c1a918428e159c2b84871d021d8a37a9ef1ed6f35e5365200d7e`. It leaves the standard cartridge and all older comparison fixtures intact.

The earlier [branch survey](camp-branches.md) establishes six unique Japanese matches. The compiler checks the archived Japanese and English cells and the name slots, then reflows the Steam sentences by word count. It keeps all ten Steam pauses, the angle brackets around “&lt;Sigh&gt;”, the em dash in Sarah’s first sentence and the moving “Okay, Sis!” response. The widest text row is 125 pixels. The last 16-pixel cell stays clear for the indicator. No wording changes were needed.

| Branch | Steam lines | New stops | Observed return | Difference from Rowan |
| --- | --- | ---: | ---: | ---: |
| Ellen 855 | 61373, 61383 | 4 | 14929 | +360 frames |
| Sarah 856 | 61412, 61425, 61436 | 5 and a moving reply | 15117 | +360 frames |
| Monika 857 | 61458 | 1 | 14387 | Same frame |

## Reading the evidence

The seven **assisted Mesen** runs reuse [Rowan’s room fixture](../tests/mesen/camp_rowan.lua). It redirects an interaction in Katarina’s room to event 852. It sets one temporary flag immediately before the matching check in event 853, restoring it upon selection. Only the Sarah cases supply the player ID and name at lookup. The actual map positions on the three natural routes remain untested.

The [original control recordings](../work/rowan4/expanded/branches/) use expanded Rowan `885321eb…`. The new image also includes Juniper’s MP and event 858 changes. The verifier checks that all seven runs have identical histories through the selection, including the 16 grants, 203 prior tile buffers and all preceding dispatches. All later calls from the return to 44:6A83 through the end of the script match after the shifts in the table. The new recordings contain 7,319 dispatch records and 35 checked dialogue frames. The pause checks compare visible pixels, tile patterns, scroll offsets, live name traversal and marker addresses. The moving reply preserves the earlier tile contents and appears in the screenshot twelve frames after movement begins.

The default Sarah period and exclamation point, Brother’s period and Latin edits all have one blank pixel between neighboring glyphs. Observed ink widths are 32 pixels for Sarah with either punctuation mark, 43 for Brother, 27 for Luna and 74 for eight W letters. The native two- and eight-character edits still follow Rowan’s Japanese fallback, which omits the English exclamation point. These two tests check the existing Japanese glyph behavior. The restored Steam punctuation is verified for the default and Latin keyboard names.

## Placement

| Event | CPU interval, end excluded | Markers | Live call |
| --- | --- | ---: | --- |
| 855 | 42:4900–49DE | 35 | 42:49C9 |
| 856 | 42:49DE–4B51 | 66 | 42:4B29 |
| 857 | 42:4B51–4BC5 | 15 | 42:4BB9 |

The three expanded directory entries use 709 new bytes. There are 116 new markers. The 69 historical EF marker bits and their old scripts stay in place outside the active directory. Edited Sarah skips the default punctuation marker. The new 184-byte guard at 45:1000 receives the fallback from 45:000D and the keyboard fallback from EF:8D75. It uses Rowan’s original masks and punctuation logic after checking bank 42, event, limit and resume address.

## Recheck

Run `python3 -B -m unittest tests.test_camp_literal` for the offline build and source checks. The following verifies the seven local recordings. For new captures, use a fresh output directory and call `c.capture(root, image)` first.

```python
from tools import camp_literal as c, juniper_checks, rowan_build, regression as r

image = c.build(juniper_checks.english(rowan_build.build(), mp=True)[0])
root = r.WORK / "camp-literal" / "2e415463"
print(c.verify(root, r.WORK / "rowan4/expanded/branches", image))
page = c.gallery(root)
```
