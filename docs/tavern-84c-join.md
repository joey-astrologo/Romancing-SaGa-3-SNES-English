# Sinon dialogue with the menu prototype

[Six protagonists and edited names](../work/tavern-84c/79940133/index.html) · [Full scene comparison](../work/tavern-84c/79940133/story.html) · [Frame data](../work/tavern-84c/79940133/results.json) · [Dialogue compiler](tavern-84c.md)

The combined prototype includes the Steam dialogue in events 84C and 84D, item help and the **Inventory** heading. The heading is an example for this check. Both Inventory and Items remain open for review. This experiment produces no release.

## What changed on screen

All six protagonists who visit Sinon reached the forest. Snes9x started each route at the title screen with the default name and four keyboard edits, `Luna`, `WWWWWWWW`, `W` and `WW`. The replays use controller buttons for selection, deletion and entry. They hold off advancing a new speech for 14 frames so the text can be captured. The recordings read state without editing it.

The named Elm pager control (`05774d11`) has 58 speech stops on each route. The Steam dialogue trial (`0cbff2ef`) and the combined prototype (`79940133`) each have 61. All three images used the same 30 combinations of protagonist and name. The ten Julian and Monika recordings for each of the two earlier images were reused after checking their identity and route.

* In the combined prototype, 1,830 dialogue captures matched the expected lettering, including previous lines still on screen. Checks covered 26,509 text markers, 585 name substitutions and 76 substitutions of keyboard edits.
* Against the pager control, every sampled field state before 84C matched. The event sequence and movement to idle B49 also matched, with earlier returns by 150 to 240 frames under these inputs. The table gives the frames saved per run.
* Against the Steam dialogue trial, the combined prototype matched all 311,100 sampled trace frames, all 30 state reports and all 1,890 screenshots byte for byte. These include the early and final images in each run. Sampling begins at frame 2500.

| Protagonist | Default | Luna | WWWWWWWW | W | WW |
|---|---:|---:|---:|---:|---:|
| Julian | 210 | 210 | 180 | 180 | 180 |
| Thomas | 240 | 210 | 180 | 180 | 150 |
| Khalid | 210 | 180 | 210 | 210 | 180 |
| Sarah | 210 | 240 | 240 | 210 | 210 |
| Ellen | 210 | 210 | 210 | 240 | 240 |
| Monika | 202 | 202 | 232 | 232 | 202 |

## Branch checks

The verifier checks the actor comparison at each old and relocated address, the next instruction and any relative skip. It pairs 175 decisions. Monika takes 84D directly at 60703 and bypasses the separate Khalid check at 60682. All other protagonists see both tests. The four earlier conditions select the correct player or companion variants at 60379, 60548, 60562 and 60585. The gallery expands to show the frame numbers for each decision.

The 295 name layout selections each reached the expected instruction on the next frame. The default and companion names use the normal path. A matching edited hero uses the short path for one or two letters and the longer path otherwise. Some speeches share a layout across both lengths.

These recordings cover the route into the forest. They do not establish results for later encounters, the camp, Mikhail or Katarina’s different openings, or the other proposed menu heading.

## Recheck

Run `python3 -B -m unittest discover -s tests -p 'test_tavern_84c_join.py'`. With the two local cartridge fixtures and the retained replays, use the following code from the project root.

```python
from tools import tavern_84c_join as j

base, joined = j.images()
report = j.verify(j.ROOT, base, joined)
```

The tool checks the complete image digests and rebuilds the combined prototype. To record into a fresh directory with two Snes9x workers and regenerate all comparisons, use these calls in sequence. Omitting the optional arguments enables reuse of existing Julian and Monika controls.

```python
root = j.ROOT.parent / "join-recheck"
j.capture(root, base, joined, controls=None)
j.capture_reference(root, base, existing=None)
report = j.write(root, base, joined)
```
