# Captains and army rewards

[Original and corrected campaigns](../work/oregano-menu/victory/edited/phase/index.html) · [Earlier spacing choices](../work/oregano-menu/victory/edited/aligned/index.html) · [Native callers and Steam source](oregano-menu-victory.md)

This private trial on Rosemary translates Steam battle 43 for Rear March and Swift March. It retains the live leader, punctuation, strategy ID, timed pause and native return. The verified image is `84638cfb1efacafebd2f09c25b0bfa5022774250b49c69f88a2e53f313743fe4`. It leaves the other awards and plain victory or defeat notices in Japanese.

## What changed in the picture

With proportional Bold, the first line contains the leader and “develops”. The second and third lines say “a new strategy” and “from the battle!” The first layout put only the name on line one. That pushed the last line to x=196. The selected wrap stops at x=147 on the last line, even for eight Ws. Each W advances nine pixels, with one clear foreground column between consecutive letters. Five columns separate the last W from the verb. Typing Khalid produces the exact default frame. The earlier keyboard comparison uses eight power-on keyboard runs and separately injects the resulting eight-byte actor values into a pre-award checkpoint. The Luna campaign below uses normal controls from power-on through both battles.

## A failure that only appeared in the second fight

The earlier `b820cb8d` layout is for diagnosis only. Its variable cost altered the army random cursor during the first notice on Luna's route. Its original fallback jump also cannot be used outside the studied display cases. The final overlay replaces that jump and the variable-cost composition path. Apply the stages together.

All three Luna campaigns use the same Snes9x 1.63 input schedule and FF SRAM. The correct English appearance on its own had hidden a battle regression.

| Observation | Rosemary | First inline attempt | Corrected |
|---|---|---|---|
| First learned strategy | Swift March | Swift March | Swift March |
| First divergence of 0361–0362 during the award | Reference | 39,843 | 39,843 |
| Match from the original input wait at 39,977 | Reference | No | Yes |
| F000–FFFF at 46,490 | Reference | First difference | Identical |
| Result at 52,958 | Victory | Commander incapacitated | Victory |
| End at 54,318 | Field, order 99 | Still in battle transition | Field, order 99 |

In the corrected run, all 49,701 route samples and all 16 screenshots outside the award match the control. The two award frames agree outside the text area. The foreground of each line matches the Bold masks. Of 52,619 per-frame observations, only 134 differ, all during the first notice. Only the army random cursor and message pointer differ in these observations. Leader bytes `F1 65 5E 51 50 50 50 50`, order, event, coordinates, field RNG, controls and the hash of F000–FFFF match throughout. These are selected state checks. The 18,370 full-WRAM hashes are pinned separately. They differ from the first drawing interval into the transition, including display buffers, and match again before the next battle. Battle log frame numbers use the route driver's shorter input clock. The table uses the actual power-on frame counter.

The 51,630-frame default-name run matches the earlier default-only trial in all 19,700 sampled battle states, field controls and screenshots. That comparison in turn is checked against Rosemary. Rear March and Swift March occur naturally there.

## Renderer and timing

Only the two existing army reader hooks at 68:BC9B and 68:D026 change in the parent code. The private renderer occupies parts of 69:A100–FCFF and 6B:1400–CD00. The assembly and table generators pin the parent, compare allocated regions with original mirrors, and check known address references. C3:0F25 sets the direct page to 0400. The code uses the current glyph scratch and restores the data bank. It never writes to the RNG or strategy logic.

The entry checks the message source, selected order and actor bytes. The original Japanese default has a separate exact match. The English name keyboard marks the first letter with E6–FF and uses 50 as padding. The later bytes accept English letters or padding. Files containing unsupported mixed or internal padding patterns are outside these tests.

The renderer checks all eight bytes for every 14-pixel block. It uses clipped, pre-shifted masks for the letters and the verb. All paths compose five mask pointers, including blanks. The three skip paths have matching instruction budgets. Rewrapping changes the visits to the native C3:12C2 shift table. A separate adjustment by original name length accounts for that work in master clocks. No check reads the name spelling, input script, RNG state or current frame to select a delay.

The assisted matrix imports the same Rosemary 35,960 checkpoint each time. It supplies a name and sets the order after selection. It covers 17 names across both orders, all eight lengths, all 52 letters, and narrow and wide extremes. For each length, both builds reach FD:C6FC at sample 163 plus the name length. All 8,430 paired samples agree on the leader, learned data and order. At 2,380 samples after the notice, the Snes9x program bank and PC from the snapshot register block and the random cursor also agree. The nine other IDs in this award pool were checked separately with both the original name and Luna. Their 4,122 full-memory observations and 18 order frames match Rosemary. These injected cases establish display behavior. They do not establish how or when those orders are learned. Other emulator cores, hardware, corrupted saves and every possible spelling remain untested.

## Reproduction

The earlier reference files must be retained under their original paths. The first block is only for generating missing references from scratch. Use fresh directories to prevent overwriting previous evidence.

```python
from tools import oregano_menu_victory as v, oregano_menu_edited as e
from tools import oregano_menu_luna as luna, oregano_menu_phase as p

base = v.rosemary.read()
trial = v.apply(base)
v.replay(v.ROOT/'paired', base, trial)
study = e.ROOT/'aligned'
e.capture(study, trial)
e.enter(study)
e.campaign(study)
e.verify(study, trial)
e.verify_campaign(study)
e.gallery(study)
for side in ('control', 'inline'):
    luna.capture(luna.ROOT, side)
p.replay(p.ROOT)
```

For retained captures, `p.build()` constructs the private image, `p.verify()` validates the trials and `p.gallery()` checks them before writing the report. All folders are inside `work/oregano-menu/victory`. Run the tests with the local source database, cartridges and assembler available.

```sh
python3 -B -m unittest tests.test_oregano_menu_victory tests.test_oregano_menu_edited tests.test_oregano_menu_phase
```
