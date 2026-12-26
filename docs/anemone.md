# Anemone · Gon and the Archfiend Palace

[Compare all three exits and eight replies](../work/anemone/index.html) · [Verification](../work/anemone/verified.json) · [Overall progress](../work/cumin/progress.html)

This private build adds seven active Steam records to the [Petunia](petunia.md) translation. They bring coverage to 949 distinct records across 345 scripts. No shared renderer changes are needed.

| Script | Steam records | Expansion bank 4F, exclusive end | What the tests exercise |
| --- | --- | --- | --- |
| 57C | 52698 | 8A50–8B38 | Charl thanks the party at the palace gate. The ordinary exit skips this scene. |
| 57D | 52726, 52731, 52739, 52741, 52747 | 8718–8A4F | Gon asks about Mitch and the protagonist reassures him. |
| 57E | 52828 | 8B40–8B79 | Trying to leave before finding Gon moves the character back inside. |

## Palace route

Thomas walks from power-on to Old Town and the entrance of the Archfiend Palace. Both builds reproduce all 140,793 frames. At frame 140,762 Thomas is just inside map 011. With no changes, turning around reaches map 010 and returns control at 141,015.

Two assisted tests change only the low nibble of F4C5 at that checkpoint. Stage 6 gives the wrong-way warning. The first text trial delayed the forced step by three frames. The final script issues the original movement command after seven English blocks and one newline, then finishes the last three blocks as the character moves. The first backward step remains at 140,928 and control returns at 141,196. Stage 7 gives Charl’s thanks. Two extra advances accommodate the three Steam pauses. The final press remains at 141,550 and control returns at 141,699 with stage 8.

## Rescue dialogue

The second controller route runs 140,400 frames to Muse’s house. The unchanged child conversation matches across 998 frames. Eight further assisted pairs assign interaction 57D to the child at frame 140,218, set the quest to stage 6 and set the A9 speaker value. Thomas remains visible. This verifies dialogue, choice of speaker, control return and change to stage 7. It does not establish a complete dungeon playthrough.

The source verifier expands Japanese B7B, BA9 and BAA separately for all eight roles. The English branch uses the same A9 mapping, including Katarina at 6 and Monika at 7. All words come from Steam. The ellipsis has its own timed beat. All eight versions return control at frame 140,970. Each retains the original party, movement, clock, funds and random cursor on the same frames. The test compares the Bold pixels of both open windows at once.

## Reproduction

The [compiler](../tools/anemone.py) adds 201 block starts to the 159 present in Petunia. Checks cover all 3,072 script selectors, 604,677 routing results, 12,288 edge cases, the complete 4F sweep, 10 palace comparisons, 12 workshop replays, the outpost, kitchen, bedroom and name checks, nine save writes and 27 reloads. Physical testing remains deferred.

```sh
python3 -B -m tools.anemone_stage
python3 -B -m tools.anemone_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_anemone tests.test_petunia tests.test_pidona_watch tests.test_primula tests.test_cumin_progress
```
