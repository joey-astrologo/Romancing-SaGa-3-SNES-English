# Hemlock · Myules, Faye and Sylvan Dart

[Combined gallery](../work/hemlock/balanced/index.html) · [Myules](../work/hemlock/balanced/town/index.html) · [Battle labels](../work/hemlock/balanced/actions/index.html) · [Spells](../work/hemlock/balanced/spells/index.html) · [Coverage](../work/story-map/hemlock/index.html) · [Results](../work/hemlock/balanced/results.json)

The private 8 MiB ExHiROM trial combines [Dogwood](dogwood.md) with [two routes through Myules](myules.md) and the [battle corrections](hemlock-actions.md). SHA-256 is `cd009fe88f64276d37d97d235f51a859445b334560d8ee9756d6b065c29e6b45`. The [hardware test](hardware-hemlock.md) remains open. Only aligned Rowan has an owner-confirmed cold restart on hardware. Keep [Juniper Events](preview-juniper-events.md) as the standard 4 MiB ROM and IPS.

## What the player sees

The Traveling Myules pub offers all three choices in English. The clue about a stranger preserves the Steam wording and takes twelve more frames to draw. Outside, the first two exchanges with Tatyana have distinct Steam replies for the player characters. Julian’s second reply takes three frames longer to appear. Both longer prompts accept the first tap three frames after the wait begins. The third encounter, the shared companion conversation at Loanne and some menus still have Japanese. The separate Equipment sign choices and journal experiments are excluded.

Faye’s name appears in the lower panel for the third enemy position. The upper panel displays Sylvan Dart on the two observed actors. Both changes appear together. All 42 spell announcements retain the margin rule. Fourteen were centered because the original difference was at least ten pixels. The other 28 keep their previous positions.

## What was measured

| Check | Evidence |
| --- | --- |
| Story ledger | 298 Steam records across 92 scripts. Controller runs reached 90 scripts, 48 with some English. The count excludes assisted replies and the end pointer of a returning caller. |
| Myules | 57 recordings, 81,280 sampled frames and 123 pictures. The three controller runs include a repeated approach to the stairs. |
| Gate and palace | 88 matching pictures, 3,072 slots, 2,023 bank 53 and 391 bank 55 markers. |
| Combat | The eight item recordings include 54,517 samples, 40 complete work RAM snapshots and 18 Sylvan Dart uses. The three additional Faye comparisons reuse those routes. |
| Menu exits | The game made contact on the same frame in 287 paired runs. In 73 pairs neither side made contact during the observed interval. |
| Camp and menus | 238 camp screens and 64 name joins, including the long edited Monika path. |
| Saves | 12 boots, nine writes, 27 reloads, 171 save pictures, six three-file restarts and six name imports. |
| Spell matrix | 116 cases with 57 casts and five extra positions. All 140,260 battle samples agree. |

The earlier `e39e6b8f` trial kept two different inactive stack bytes in the Supreme Balm case. Moving the delay before the drawing operation fixed this. The two images differ only within 5E:6CC5–6CFC. The final assisted Sylvan Dart probe returns two master clocks earlier on the same scanline. The separate name test returns at the original clock. One later background capture catches a different forest lighting phase. The paired images match previously observed frames. See [probe details](hemlock-actions.md).

In the spell matrix 334 of 125,830 brightness writes moved horizontally by up to 34 master clocks. Every affected write stayed in vertical blank, on the same frame and scanline, with the same value. The full ordered offsets have their own regression check.

## Reproduce

Run `python3 -B -m tools.hemlock_preview --stage` to rebuild, recheck the private evidence and stage the matching image. The [exporter](../tools/hemlock_preview.py) refuses to overwrite a different image. Run `python3 -B -m unittest discover -s tests -p 'test_hemlock*.py'` to exercise the [combined checks](../tests/test_hemlock.py). The [Myules tests](../tests/test_myules.py) cover the branch and record mapping separately.
