# Inside Muse’s house

[Marigold comparison](../work/marigold/4d5f1b84/story/index.html) · [Isolated comparison](../work/pidona-story/paired/index.html) · [Paired measurements](../work/marigold/4d5f1b84/story/results.json)

The trial brings **20 Steam records in 12 scripts** to the original Old Town bedroom. The tested scene begins when Charl offers to enter Muse’s dream. The earlier meeting at the front door still uses the existing 54E pilot.

## Where the dialogue appears

| Script | Steam records | Evidence |
| --- | --- | --- |
| 557–559 | 66993, 67002, 67011 | Each child at Muse’s bedside during the illness |
| 55A–55C | 67017, 67023, 67029 | The same three conversations after recovery |
| 55D | 67042 | Charl asks for quiet before the emergency |
| 55E | 67051, 67058, 67117, 67143 | Charl explains the serum and each protagonist responds |
| 55F | 67153, 67155, 67157, 67165, 67223, 67228 | Remain, join or wait, then a warning and the party leader’s decision |
| 562, 563 | 67464, 67502 | Six or five members prompt a smaller party |
| 564 | 67532 | Charl and the party enter the dream |

Steam wording and punctuation are retained. The source check reconstructs the Japanese bytes, including the common endings called in the Julian text. The cartridge keeps the original A9 role, selecting each of the eight Steam answers in 67058 and 67165. In 67228 the four women share one Steam reply. No player-name renderer changes are needed.

## Controller and quest evidence

The 140,400-frame Snes9x walk starts from power-on and uses the repaired [Thomas route](../work/verbena/trial/repair/). After the free night, Thomas walks south through the trees, turns west into Old Town at 138437, crosses the bridge and approaches the house at 139572. The native door sequence starts at 139633. Both sides reach map 301 and the same conversation. The complete field trace for this walk has SHA-256 `79ea6e00bebbc654e9932d6a05ced3c6a3c0647c0cad02dada898e0a96ba7349` on all four images.

**The 20 additional pairs use a later quest state.** Each side reloads its own front-door checkpoint. The fixture sets the low nibbles of F4C4, F4C5 and F489 for the later household, quest step and residents. The stage tested is 8 for rest, 9 for the illness and D for recovery. Each speaker probe sets F4BE to an A9 role from 0 to 7 while Thomas remains the actor. The five- and six-member fixtures also set F319 and the identities in the extra party slots. The game handles every subsequent movement, interaction, script jump and choice. Reaching those later flags through the full quest remains unverified.

- The six short child and recovery scripts and Charl’s request return control on identical frames. All role checks retain stage A at the menu.
- The third answer returns control at 141742. The first follows the unmodified 560 refusal branch. The second follows 55F to 562, 563 or 564 with the native party tests unchanged.
- Steam gives Thomas a second page at 67165. His English replay adds a three-frame A tap at 142000. The larger parties turn a second page at 142970. English retains the pause in 67464 and uses the same sentence break for 67502. All final dismissals use the original schedule.
- The slower replay delays the last tap in 564 by 200 frames. The final words remain visible at 143150. Both versions run 570 at 144216 and end at FB:8063 with stage F, a party of two and 2,620 aurums. The next speech is still Japanese.
- All 198,576 frames per side agree on coordinates, map, active flag, random cursor, clock, money and the F000–F4FF party and flag digest. The verifier checks every new glyph address, every pause, and the precise white and selected red pixels in 174 English screenshots, including windows left open behind replies.

For polish, Charl’s 67051 breaks between “Lady” and “Muse.” The default balanced lines fit with normal spacing. The two-word title could stay together on the second row in a future line-break review. The character selection after 562 and 563 still shows Japanese roster labels. The “remain” continuation in 560 and dialogue after entering the dream are outside this trial.

## Storage and reproduction

The isolated image on Verbena `613cb629` has SHA-256 `c4e0de1c62a54564c883dde42c457037e8fd93568ee975402d83294fc7487aed`. The compiler uses 3,986 bytes in 4D:C558–D20A and 4D:D6B8–D996 including separators, with marker bytes at 51:AECB–B061 and 51:B0F7–B152. Mesen verifies 3,072 selectors, the complete 65,536-cursor bank and 8,648 additional edge cases. Of 3,304 marked starts in this bank, 737 belong to these scripts. The Lotan kitchen selector and timing restrictions still apply.

The combined comparison uses the earlier Marigold trial `4d5f1b84` versus its `4da7b329` control. This preserves the private regression evidence from before the Robin split. All 42 recordings reproduced their isolated counterpart’s full field trace and pictures.

Run `python3 -B -m unittest tests.test_pidona_story` to check sources, guards, the isolated pair, bank and selector probes, and the combined replay. To reproduce the isolated captures in a fresh folder, run the following in Python from the project root.

```python
from tools import pidona_story_check as c, directory_trial

u = c.u
control = c.g.verbena.read()
image = c.g.build(control)
root = c.g.ROOT / "repeat"
u.paired(root, control, image)
directory_trial.sweep(root, image, [], direct=True)
c.qc.run.probe(root / "bank", image)
print(c.probes(root), c.verify(root, reference=c.ROOT))
(root / "index.html").write_text(c.gallery(root))
print(c.joined())
```
