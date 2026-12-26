# Buckthorn unarmed commands

[Compare the cave recordings](../work/buckthorn-arms/balanced/index.html) · [Timing and counts](../work/buckthorn-arms/balanced/results.json)

The flame below the stairs on Julian’s way to Monika opens an unarmed list. The two rows also return after switching to the swords. Both use Steam wording and the project’s Bold font.

| Source | Steam | Command | First white pixel | Last white pixel |
| --- | --- | --- | --- | --- |
| FD:9A0D パンチ | skills 1 | Punch | 33 | 63 |
| FD:2DA6 サミング | skills 151 | Eye Gouge | 33 | 86 |

The inside of the frame spans x30–95. Both names align with Broadsword and Parry. Punch leaves 3 and 32 clear pixels, Eye Gouge leaves 3 and 9. The dark outline adds one pixel. Each selection keeps the original four-cell panel, cursor, highlight, adjacent rows and points. The native refresh replaces one half of a row at a time. For example, switching Eye Gouge to Defend at 146461 briefly shows the new upper half and the preceding lower half in both recordings. The new label finishes on the same frame.

## Scope

The guarded reader serves the two list origins in event 04A1, in the FD bank, at width 4, with the corresponding source, row and length. The B return for Punch accepts either 8 or 10 after Flee and Defend. The name directory index must be 2 and the variable-length mode active. To skip one kana the renderer temporarily requests two more kana using directory index 7. It restores index 2 and preserves the caller’s scratch byte. Eye Gouge uses fixed width. The two rows share the existing switch and B handlers. The red target, speech bubble and enemy panels are independent and remain unchanged.

New code occupies guarded parts of ED:7180–71B4, ED:771C–77A5, 68:C796–C805, 6A:C728–C7BF, 6A:E888–E91F and 6E:CAA4–CB7F. Eye Gouge uses 128-byte halves at 6D:3D40 and 6D:4E82. Punch reuses EA:0800 and EA:0870. Existing sites are 68:C277, 68:C2D8, 68:6B1A, 68:6C4C, 68:C70E and 68:C73E. The builder checks prior readers, stock bytes, mirrors, direct references to new space and active event spans. It also checks both Steam matches, the original two directory lengths and the reused strips.

## Evidence

* The standalone parent is repaired Broadsword a27bd7de. The result is c2902f231fbc693f101817a7abba3d2901e33ad499af27a3bd56703bd852688e.
* Snes9x resumes the recorded 140864 controller checkpoint. It follows 4,936 approach samples and compares 4,615 frame pairs across the overlapping first-list segment and four branches. Only the unarmed rows change on 1,256 pictures. Every changed row is checked against the Bold ink and outline, including the slides, clipped edges and split refresh.
* The 60- and 16-frame schedules exercise Flee, Defend on both rows, cancellation, switching and reopening. Separate branches confirm Punch and Eye Gouge. All compared outcome data stay equal. Of 218 CPU samples, differences are confined to the active draws at 145668–145672 and 146232–146237. The verifier limits WRAM differences to the drawing state, stack and four tile strips.
* Mesen exercises 33 paired assisted requests on entry and 33 on restoration. Nine matching requests replace the expected strips. The others preserve the native buffer. Some synthetic return clocks change. The three older sword aliases differ by 40 master clocks on B. Eight rejected Punch requests return one scanline later at one checkpoint. The test pins every clock exception, stack, return state and frame.
* The same standalone image passes 137,415 Thomas samples, 66,609 later samples with 60 pictures, and eleven earlier palace controls including Khalid and the extended Katarina third battle. These use independent captures under work/buckthorn-arms/twelve.

## Reproduction

Use fresh directories. The combined build may pass its own parent and trial to the same functions. The earlier checks reference Purslane, so the standalone report supplies those separately.

```python
from tools import buckthorn_arms_check as c
u, m = c.run, c.m
base = m.parent()
trial = m.apply(base)
root = m.ROOT / "recheck"
u.record(root, base, trial)
u.entry(root, base, trial)
u.assisted(root, base, trial)
report = c.publish(root, base, trial, prior=m.ROOT / "twelve")
assert c.verify(root, base, trial, prior=m.ROOT / "twelve") == report
```

Run the focused unit tests with `PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_buckthorn_arms.py'`.
