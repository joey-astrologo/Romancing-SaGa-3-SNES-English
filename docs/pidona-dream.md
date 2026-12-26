# Pidona Old Town and the dream arrival

[Before and after, with the selected menu choices](../work/pidona-dream/paired/index.html) · [Earlier bedside sequence](pidona-story.md)

This study translates **13 Steam records in 10 events** on Marigold `363577c1`. Six records are reachable directly from the repaired Thomas walk. The other seven have paired evidence from later quest states. No new name handler is needed.

## The dream

The 570 replay follows Thomas and Charl from the front-door save point. It uses the same later story flags as the bedroom study, with the same delayed final input. The Japanese side reproduces the entire earlier [Marigold recording](../work/marigold/363577c1/story/enter/trial/field.tsv) through frame 145499. Both new recordings agree on every field trace column until the game selects 570 at 144216.

The Steam question at 67948 takes six drawing commands. The Japanese question takes five. The original automatic pause lasts 132 ticks in each run, beginning at 144707 in Japanese and 144708 in English. The two pages at 67954 both wait for the player. Matched A presses at 145600 and 145840 put both versions into B49 at 145846. They agree on position, active status, clock, RNG, funds, party and story flags through 146849. This checks the entry sequence only. It does not establish a complete dream playthrough.

## Street conversations

The recording begins from power-on. At 138437 Thomas enters map 003 and can take six routes. Each resumes from its own cartridge’s checkpoint with ordinary controller input. The five outdoor routes repeat with CE set to 3 before the conversation for the Divine Order variants.

| Event | Steam | Speaker and outcome | With CE = 3 |
| --- | --- | --- | --- |
| 574 | 68131 | The western gate and the Matriarch | 57B |
| 575 | 68142 | The refugee near the northern stairs | 57B |
| 576 | 68153 | The woman by the hole discusses housing costs | 57A |
| 577 | 68162 | The Archfiend Palace entrance | 57B |
| 578 | 68172 | A warning about treasure seekers | 57B |
| 579 | 68181 | The neighbor in room 303 praises Muse | Same script, no CE branch |
| 57A | 68197 | Account of the Divine Order emerging from the hole | Assisted |
| 57B | 68211 | News that the Divine Order went to New Town | Assisted, all four callers |

Steam adds one pause in the gate, housing and palace speeches. Each English recording uses one extra tap inside the reading interval and dismisses the final page on the same tick as its Japanese counterpart. All ten ordinary street pages and the Divine Order messages retain their original window anchors. The treasure warning uses the existing four-row window. No letter-width or spacing override is needed.

## Charl’s invitation

Event 567 uses Steam 67609 for the three-page thanks and 67622/67624 for the two choices. All three fixtures set the recovery flags at the same front door. Two additional A taps at 140180 and 140395 advance the new pages. The six-member case additionally sets the party size and identities. Menu ink and the native gate for six members are both checked.

| Action | Result | Control returns |
| --- | --- | ---: |
| Add to party | Charl in the second slot, identity 10 in hexadecimal | 140956 |
| Never mind | Thomas remains alone | 140940 |
| Six members | No invitation menu and all six retained | 140706 |

## Verification and storage

The paired check covers 16 runs per cartridge, 162,802 frames on each side, all 372 new marked blocks, every new manual pause and 30 English frames with exact pixel comparisons. The Mesen pass compares all 3,072 event selectors with Marigold, all 65,536 cursors in bank 4D and 8,648 edge cases, including the guarded Lotan fallback.

The only edits besides checksum fields are the ten guarded slots and these script and marker spans. The earlier branch at 560 remains unchanged.

| Script | Inclusive span | Marker bytes |
| --- | --- | --- |
| 570 | 4D:D998–DABF | 51:B153–B177 |
| 567 | 4D:DBE8–DD24 | 51:B19D–B1C4 |
| 574–577 | 4D:F330–F593 | 51:B486–B4D2 |
| 578–57B | 4D:F7B0–FA62 | 51:B516–B56C |

The isolated image has SHA-256 `4e9d65c1102ab36b5e11baf7633c1f9b33409d4e689030405d958f7653a204ab`. Run `python3 -B -m unittest tests.test_pidona_dream` for the retained evidence. To record another comparison in a fresh directory, run the following in Python from the project root.

```python
from tools import pidona_dream_check as c, directory_trial

root = c.g.ROOT / "repeat"
base = c.m.read()
trial = c.g.build(base)
c.u.paired(root, base, trial)
directory_trial.sweep(root, trial, [], direct=True)
c.prev.qc.run.probe(root / "bank", trial)
print(c.verify(root, reference=c.ROOT), c.probes(root))
(root / "index.html").write_text(c.gallery(root))
```
