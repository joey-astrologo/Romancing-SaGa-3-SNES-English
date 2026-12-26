# Washed ashore

[Both landings](../work/larkspur-shipwreck/217742a4/index.html) · [Script assembly](../tools/larkspur_shipwreck.py) · [Controller tapes](../tools/larkspur_shipwreck_run.py) · [Checks](../tools/larkspur_shipwreck_check.py)

The parent is [Storm](larkspur-storm.md) 4b1b8bd5. This study’s SHA-256 is `217742a436c404bdf026899e59e0aadbebede65e634e5664315f6376a95ed0de`. Seven provisional Steam records are new.

| Route | Event | Bank 73, end exclusive | New Steam lines | Previous lines retained |
| --- | --- | --- | --- | --- |
| Julian | 4C1 | 3450–34B7 | 48644, 48646 | — |
| Monika | 4C0 | 3C00–3F8E | 48539, 48542, 48548, 48556, 48586 | 48529, 48575, 48595, 48606 |

The existing 4C0 pilot selector at 42:71B3–73CC is checked by range and hash. Every previously translated block and its padding are reproduced, with all four old pictures pixel-identical. 4C1 had no selected replacement. No shared reader changed.

## Evidence

Both recordings use the prior reunion checkpoints. The controllers find the missing companion, climb the stairs to 4BB and start the five-monster battle. Monika uses the earlier cave role and flame setup. The low-level party lost with repeated A on this controller route. At the first command the test sets only current and maximum HP in the seven battle records. It checks 470, 235, 235, 235, 235 for the enemies and 81 and 69 or 95 for the allies before setting the enemies to 1 and allies to 999. The ROM does not include this fixture. Controller input drives the victory and separation. This verifies the real script and the displayed result of an assisted fight. It does not prove an unassisted victory.

The command starts, victory sequence and sailing transition have identical full WRAM hashes on every frame through the last sample before either landing. Over 24,445 paired frames, controls, activity, stack depth, map, coordinates, RNG pointer, clock, money and party block match. The return to field control occurs at 167,978 for Julian and 182,739 for Monika. Both walk again with one companion removed. The two final pictures and prior battle command pictures agree.

All 14 English panel samples, including repeated pauses before speaker changes, match the Bold pixels exactly. All 175 positions were reached. The Mesen sweep covers 147,912 marker decisions, 1,778 bank 73 marks, 7,069 prior-bank marks and 3,072 selectors.

## Reading notes

On Julian’s route, “Lady Monika...” stays on screen for the original 130 samples before the rest of the text appears. The manual wait starts two frames later. Monika’s three replies and their speaker changes retain the SFC prompts. Steam split 48542 and 48548 into two parts and 48556 into three. The SFC shows each complete reply at one pause. A 14-cell window keeps the words together. Review the density of the four-line reassurance in 48556 and the brief double taps needed for the existing speaker changes at final polish. The longest extra draw takes 24 samples before 48556 reaches the manual wait. The following pause and all later commands still accept the original inputs. The narrower preset resumes before “Julian...”.

Run `python3 -B -m unittest discover -s tests -p test_larkspur_shipwreck.py`. Use `tools.larkspur_shipwreck_run.record(folder, cart)` then `tools.larkspur_shipwreck_check.joined(folder, cart, digest)` on a fresh paired image. The isolated replay uses `s.parent()` and `s.build(s.parent())` under `control` and `trial`, respectively, plus `larkspur_pool_run.probe(root/'routing', cart)` on the trial.
