# Thomas’s battle notices

The [first comparison](../work/rosemary-battle/exact/index.html) and [guarded comparison](../work/rosemary-battle/guard/index.html) show all ten notices in Snes9x controller replays from power-on. They start with Rosemary `49e1a595`. The two independent results are `9b3bf470` and `830a3da1`. The guard keeps the same visible result throughout the replay. For later integration, also apply the [item timing correction](#item-timing-correction).

| Local Steam source | English notice | Representative frames |
|---|---|---|
| System 295 | Formation broke! | 56,269, 77,597, 100,943 |
| System 325 | HP Increased! | 40,186, 41,750, 57,878, 61,058, 89,270, 92,158 |
| System 339 and item 41 | You receive / Cudgel! | 61,150 |

The formation warning has 17 empty pixels on its left and 18 on its right. Cudgel replaces the item placeholder with the local Steam name on the second line, following the established left alignment of two-line awards. The health notices reuse Aspen's Bold artwork. These are victory notices, so the spacing before the exclamation mark follows the existing one-pixel convention. The separate three-pixel standard applies to speech bubbles.

## Coverage and timing

- The formation handler enters at `C2:0C23` and keeps the native return address, table lookup and panel setup before handing off to the original cleanup.
- The health handler at `C2:CD9B` selects columns and rows in hexadecimal. It covers column 0F and rows 05 and 15. For other rows it substitutes the known HP suffix table result and rejoins at `C2:0714`. Keeping the native call stack was necessary to reproduce the earlier HP cases exactly. An earlier attempt to widen the old hook changed a later outcome.
- The 20-byte local entry at `C2:FFCE` ends immediately before the original developer signature. The preceding 96-byte Mirage Blade strip remains intact. Tests check the mirror, signature, the packed stream containing an incidental 02:FFCE byte sequence and local and long references. The remaining code and graphics occupy verified mirror bytes starting at `61:C200`, `61:C800`, `61:D680`, `61:D830`, `61:DB00` and `61:DE40`.
- The first item reader is called at `C2:CEE6`. It routes item 41 to the Cudgel tiles and all other IDs to the previous `D8:DE70` handler. The independent guard also checks the system code.

Both replays check all 137,415 field observations, 129,416 battle observations, 2,519 detailed frames and 63 full checkpoints. Controls, actor, RNG and outcome agree. Seven draw samples have different intermediate drawing state. The checks pin all 743 changed RAM samples, cover the earlier seven HP cases, and compare the CPU and sound portions of all 63 checkpoints exactly. At 61,084 and 61,101 the following notice has started to clear work RAM while video RAM retains the previous HP tiles. The verifier checks those tiles against frame 61,064. All 604 differing video frames match the expected Bold pixels, including the partially drawn Cudgel on frame 61,140. Pixels outside the ten panels are identical.

## Received and destroyed items

A full bag bypasses the drop routine at `C2:E09C` when the final inventory slot is occupied. The [earlier full-bag replay](battle-aspen.md) exercises that route. The second notice in `C2:CE72` is instead selected by destruction flag `$091C` bit 1. The weapon removal code at `FE:E415` and `FE:E43E` consults bit 7 of byte 13 of the skill record at `FE:0F00 + 14 × ID`. The second path to the notice at `C2:6625` also checks the actor and command. Among the 256 records, only skills 8, 10–14 and 92 set the bit. Checking the attached techniques of weapon records 8–79 shows IDs 13, 15, 18, 36, 37, 45 and 46 with a marked technique. Cudgel’s record has FF in both slots. No normal path to the destruction message for Cudgel was established.

The [control](../work/rosemary-battle/guard/forced/control.png), [initial trial](../work/rosemary-battle/guard/forced/trial.png) and [guarded result](../work/rosemary-battle/guard/forced/guard.png) are **assisted**. The harness restores frame 61,131 and sets that flag at 61,135. This intentionally inconsistent state produces a mixed-language notice in the initial trial. The additive guard requires both item 41 and system code 13 hex. Destruction code 14 hex returns the original Japanese notice exactly. The ordinary guarded replay differs from the first trial only in five transient stack bytes at 61,138 and one stack byte plus drawing scratch byte 09FA at 61,139. The video stream and every full checkpoint match between trials.

## Item timing correction

Forest items 1 and 2 later exposed a timing difference after victory in the two earlier item readers. Even returning to the original routine after checking the item costs clocks. The separate `tools.coriander_battle_clock.apply(image)` layer requires the guarded version and restores the original timing. It retains the receipt versus destruction guard. With Coriander the resulting SHA starts `26970de5`. With guarded Tarragon it starts `2bf86b4b`.

The setup at `C2:CE72` has fixed origin 04,04. The replacement at `C2:CED8` installs the second-line coordinates 04,06 together, pops the same selector, and begins the original `C2:0707` pointer calculation. The long call still pushes return address `C2:CEE9`. Its 48-byte continuation at `61:E230` completes the lookup. It jumps directly to `D8:DE70` for every non-Cudgel ID, and to the guarded reader for Cudgel. A redundant SEP on the taken branch replaces two NOPs to compensate for the branch cost. The original entry, setup routine, display pointers, tile handler, guard, free mirror and all direct pointers into the new code are checked before installation.

Both forest item schedules match the earlier Rosemary captures on all PNGs, five work RAM samples per run, compressed party records and core reports on both corrected cartridges. The 95.bin samples are after the field return and do not establish the reward ID. The independent display fixture tests IDs 1, 42, 219, 220 and 255, a destroyed item 45 and both normal and forced-destruction Cudgel. Comparing 18 full Snes9x snapshots per case yields 144 matches, using Coriander for Cudgel and its story-only variant for other items. The input changes for these eight cases occur in the test harness after restoring a single checkpoint.

## Rechecking

Run from the project root with the local inputs and recordings in place.

```sh
PYTHONPATH=. python3 -B -m unittest tests.test_rosemary_battle tests.test_coriander_battle_clock -v
```

The first two modules `tools.rosemary_battle` and `tools.rosemary_battle_guard` each expose `apply(image)`, `replay(root,control,trial,workers=2)`, `verify(root,control,trial,write=True)` and `route(root,session,digest)`. Omit the write argument for read-only verification. The guard alone can also be added with `guarded(image)`. Both `standalone()` methods recheck the existing galleries. The guard’s `assisted()` reproduces the destruction comparison. The clock module exposes `capture(image,root)`, `verify(image,root)` and `assisted()`.

The [next four notices](../work/rosemary-battle/review/index.html) show actual Japanese images alongside separate Bold width studies. Neither Rosemary overlay changes these notices. System 326 uses SP in Steam and WP in earlier translation work. System 331 fits after reflow. System 330 at 151 pixels exceeds the 136-pixel text span and also the 144-pixel flat background. The exact two-line Steam version needs 98 and 50 pixels on its two rows.
