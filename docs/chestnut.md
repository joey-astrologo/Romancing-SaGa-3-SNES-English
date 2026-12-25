# Chestnut · private 8 MiB trial

[Combined gallery](../work/chestnut/restored/index.html) · [ROM](../work/chestnut-hardware/RS3-Chestnut-ExHiROM.sfc) · [Results](../work/chestnut/restored/results.json) · [Updated tracker](../work/story-map/chestnut-restored/index.html) · [Integration tests](../tests/test_chestnut_preview.py)

The test ROM has SHA-256 `435fca6b531eb061feb479d579572d11a62b5f45798411222ae9b59897ed6d2a`. Use a separate save. Only aligned Rowan has a confirmed physical cold restart. The standard [Juniper Events](preview-juniper-events.md) uses the earlier translation and includes the same journal correction.

## Combined results

* [Monika and Katarina](../work/chestnut/joined/palace/restored/index.html) now use Steam records 72831 and 72788. Both versions reach the next script at frame 17,230. The controller-only runs check 18,070 Katarina frames, 24,851 Khalid field frames and 6,684 boss samples. Three assisted branches and twelve edited names cover alternate callers. The next question is still Japanese.
* [Setup](../work/chestnut/restored/profile/index.html) covers 34 paired selections. [Defend and Flee](../work/chestnut/restored/commands/index.html) and cancellation cover ten cases, 49 calls, 9,460 states and 784 video samples. The 116 spell cases and five extra positions match Beech across 140,260 battle samples and 125,830 brightness writes. Fourteen names moved at the ten-pixel cutoff in Beech. Twenty-eight retain their positions.
* [Events](../work/chestnut/restored/journal/index.html) preserves the original 41 conditions, 456 technique records and 1,304 columns. The journal is still Japanese. The 27 journal pictures include a deliberately populated 18-row list.
* All eight item runs agree with Beech for 54,517 frames. The 90 wallet samples cover 15 values. Two exit images caught a torch pose absent from the short control. Both whole frames match Sycamore 8558, Catalpa 9998 and Beech 11438. The test pins that full image. Camp checks cover 238 pictures and 64 word joins.
* All 3,072 directory entries, 391 bank 55 markers and 1,752 bank 53 markers passed. Twelve boots, nine writes, 27 reloads, six restarts and six name imports passed.

The 277 installed Steam records cover 75 scripts. The extended controller recordings reached 74 scripts, 36 with English. A pointer at the exclusive end can equal the next event’s first address. Twelve apparent visits disappeared after logging the limit on the three shorter recordings and applying the same check to all eight characters. Two of those twelve had English. The older tables use the original counting method.

Two proposed versions of three subsequent action panels failed the campaign. `f0f64a8d` diverged in the forest. `b360c603` passed the army comparison but changed a Loanne street fight. Neither is part of the test file. The revised code is a separate Dogwood study.

Run `python3 -B -m tools.chestnut_preview --stage` to rebuild, check the recordings and stage the trial. Run `python3 -B -m unittest discover -s tests -p 'test_chestnut_preview.py'` for integration tests.

## Earlier component studies

[Three palace branches](../work/chestnut/exile/index.html) · [Right-hand profile](../work/chestnut/profile/index.html) · [Defend and Flee](../work/chestnut/shortcuts/index.html) · [Script coverage](../work/story-map/chestnut/index.html) · [Tests](../tests/test_chestnut.py)

[The builder](../tools/chestnut.py) begins with [Beech](beech.md). The trials below have different checks. The separate captures below document the development sequence.

| Test image | Changes | Checks |
|---|---|---|
| 82202349 | B66, B62 and B63 | Haircut, confession, three branches and 18 edited names |
| abde5911 | Adds B6B | Exile, all prior name cases, 3,072 lookups, 1,722 bank 53 and 391 bank 55 markers, campaign, six camp routes and saves |
| 25558c5f | Adds the confirmation profile | Control for battle shortcuts |
| 7dbee234 | Adds Defend, Flee and canceled commands | 34 steering pairs, 12 setup pairs and ten shortcut pairs |

### Palace

The [haircut](throne-hair.md) and [confession](throne-confession.md) lead to [Mikhail’s terms](throne-exile.md). Five distinct Steam records bring the tracker to 275 across 73 scripts. The Steam pause at 72826 is checked in the script and excluded from the translated record count.

The English side of the gallery combines two passes. Both have the same second page of the confession. On the B60 routes all 5,704 recorded frames before Mikhail’s answer agree. The equivalent B61 comparison covers 5,605 frames. The shorter name study holds the confession open. The complete run presses A at frame 77,200. The game reaches the same pause and responds on the next frame. The Masquerade item reference still reads the six original name bytes after all 18 assisted edits.

The two bank probes check the entire marker layout, including the older Caldawing and palace entries. The [safety results](../work/chestnut/exile/safety.json) include 12 boots and 27 reloads. Khalid’s unassisted route compares 24,851 field frames and 6,684 boss frames. The haircut, confession and terms shown in this report use checkpoint branches. They are excluded from the controller coverage counts.

### Interfaces

The [confirmed profile layout](sycamore-profile.md) retains the game’s native formatter. The combined version matches all 68 earlier Snes9x start records after accounting for the cartridge digest. The counter readings at the confirmation prompt also match both diagnostic runs. There are 360 possible setup combinations, so the recorded subset leaves room for additional controller testing.

The [battle shortcut study](battle-shortcuts.md) covers five characters, four positions, 49 draws, 784 video samples and 9,460 combat state samples. Twelve English names return on cancel. The narrow assisted Balm case and blocked escape message remain open. Three later action panels on the Defend route still need English.

## Recheck

```sh
python3 -B -m unittest discover -s tests -p 'test_chestnut.py'
```

The combined profile test verifies the hashes and exact input spans in addition to the composition check. The palace test runs both builds against their recorded predecessors, then checks the matching frame and story transition across the two studies.
