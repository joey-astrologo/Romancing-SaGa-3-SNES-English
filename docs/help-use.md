# Using the field help in play

[Compare the live screens](../work/help-use/final/index.html) · [See the measured results](../work/help-use/final/report.json) · [Review all 145 descriptions](help-atlas.md)

The private 8 MiB experiment now covers held controls, the four nested selection menus, a spell cast in combat and the return to the forest. The 145 descriptions and their page masks come from the earlier [full native help trial](help-atlas.md). No release builder calls this experiment.

## What changed

The [additional routine](../asm/help_modes.asm) extends the same 120-frame timer to Forget, learning a mastered skill, moving skills and moving spells. It runs on the idle branches at C5:3EC9, 3FFC, 41C0 and 5746. The game still performs the actual remove, learn and swap operations. Selecting the same description again resumes its count after the panel has been hidden.

One issue appeared only after closing the menus. The original routine at C5:6997 puts a line count into the window HDMA table. The game hides the panel at C5:69E5 but leaves the count in use. Squall normally uses one row. Showing the expanded two-row panel left 18 hex in 7E:57B7 instead of 08 hex. The changed transfer timing affected the horizontal counter sampled at C0:01A7. On frame 15051 the game seeded field randomness with F2 instead of F6. The first differing sprite appeared on frame 15097 and the next encounter diverged.

A diagnostic checkpoint changing only 7E:57B7 restored the seed. Isolated checks of the secondary transfer queue, help variables and menu scratch values did not. The revised cartridge restores the original HDMA height at the FF dismissal path of C5:4295, using the previous number of rows for each ID. There are 38 one-row and 107 two-row originals. Other IDs have zero entries and keep their original behavior. The replay now reaches the seed write at the control's exact master clock, 1083908062. The patch leaves the random generator and seed calculation intact.

## Evidence

- Three paired Mesen boots hold Down for 135 frames and Up for 60. There were 48, 49 and 49 help draws. Actor data, cursor, mode, sprite memory, battle state and sampled battle randomness match across 9,135,254 bytes per pair. The [extended route](../tests/mesen/help_return.lua) also compares 644,448 bytes of field sprites and actors from frames 15090 through 15500. Full WRAM checks allow only the pager and menu transfer scratch during the menu and six menu scratch bytes afterwards.
- Thomas casts Squall in the forest under controller input. His MP changes from 6 to 5 at the same action on both cartridges. His field menu still shows the remaining 5 of 6 after selecting Squall. The Japanese battle announcement remains intact. This route establishes a battle cast and field menu interaction. It does not demonstrate spending MP on an out-of-combat spell.
- The [nested fixture](../tests/mesen/help_modes.lua) starts at matched field checkpoints from the extended cold boots. Khalid exchanges Parry and Artful Slash. In another run he forgets Artful Slash. Only after verifying its removal does the fixture set its learned bit to permit relearning. A third route replaces Thomas's innate spell setup with two movable entries for Squall and Lunar Light. Both sides receive identical assistance. Across 2,443 paired frames all 1,024 actor bytes, 544 sprite bytes and four selection bytes match per frame. The check verifies raw help pixels and background planes for 1,132 visible frames and six automatic turns.
- Snes9x 1.63 af870e0 and bsnes 115 each reproduce six paired controller screenshots, including both pages of Artful Slash. Snes9x also exposes six matching state samples. The bsnes core exposes no equivalent state here. Its high-resolution output averages neighboring columns, which the pixel check handles separately. These core checks cover field navigation and page turns. Mesen supplies the extended field and nested checks.

The [checks](../tools/help_use.py) also match 24 Mesen help screenshot pairs against exact foreground coordinates and compare unrelated pixels outside the animated actor portrait. Two further combat and forest pairs match fully. Individual animation poses can vary in screenshots even when end-of-frame sprite memory agrees. Additional input timings, other hardware and every possible secondary queue owner remain unproven. The earlier complete list sweep was performed on the aligned Rowan trial. The new merged image reuses those same description masks and has the focused checks above.

## Private merge order

Use the complete `help_merge.attach` operation. The intermediate layout alone retains the stale HDMA window issue. The [builder](../tools/help_merge.py) pins both original images and hook bytes, checks the reader code, verifies unused expansion mirrors, and updates both checksums. The [additional code](../tools/help_modes.py) occupies 45:6500–677F in the existing pager reserve. Banks 53 and 54 remain unchanged. Install the optional live-name hook **before** help. Its original mirror guard compares 45:5000–5FFF to C5:5000–5FFF, where help later modifies calls.

```python
from tools import (camp_elm, creation_back, creation_delete, help_merge,
                   help_use, juniper_names, juniper_tavern, rowan_build)

parent = rowan_build.build()
source = juniper_tavern.expanded(parent)
image = camp_elm.build(source, center=True)
image = creation_back.apply(creation_delete.apply(image))
# For the current Elm name reader, uncomment the next line before attaching help.
# image = juniper_names.install(image, align=True)
trial = help_merge.attach(image, parent[1])
```

The shortcut `image, trial = help_merge.pair(parent, names=False)` gives the recorded control and trial. With `names=True` the guarded combination builds on the named Elm control. That combination has a build check here but no separate emulator result.

| Name hook | Control SHA-256 | Trial SHA-256 |
| --- | --- | --- |
| Off | `830260dbfec62a83cfc26af4f2321ee5d34373416f25b6740bd937dcef784626` | `65bfc5ae2fc98cc931f54a930249d1ab76456c5e8b1786fca1e6c80858865cf7` |
| On | `9b7f63453fe1b4bc30a4f31257b3d6e92a2225adb48e88fc674594ce2cd7029e` | `05774d11bb358ae16cfaf9e4e4ba8cb6a37f5ffd506234bcc150b148dc418208` |

For a fresh run choose a new private directory under `work`, then use `help_use.record(root, image, trial)` and `help_use.gallery(root, parent[1])`. To recheck existing evidence call `help_use.verify(help_use.OUT, parent[1])`. Run the focused tests with `python3 -B -m unittest tests.test_help_use`.
