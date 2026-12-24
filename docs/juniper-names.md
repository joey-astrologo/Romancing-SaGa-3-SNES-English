# Controller-entered names in the war camp

[Edited Monika before and after](../work/juniper-names/index.html) · [Default name spacing comparison](../work/juniper-names/cb569a30/spacing.html)

These private Snes9x runs start with blank FF saves. They select the hero, type each name using the controller, walk through the forest and reach the camp without a save state, event redirect or memory write. A separate scratch search used in-memory checkpoints to find controller delays that avoid extra encounters. The recorded verification runs all start from power-on.

| Selected hero | Entered names | Branch after 852 | What the script actually asks for |
| --- | --- | --- | --- |
| Julian | JulianA | 853, 854 | Monika. The Steam reply does not call Julian by name. |
| Thomas | Luna, WWWWWWWW | 853 | Two live Thomas names, each with an attached period. |
| Ellen | WWWWWWWW | 853, 855 | Sarah, using her default name. |
| Sarah | Luna, WWWWWWWW | 853, 856 | Sarah’s entered name with an exclamation mark. |
| Monika | Luna, WWWWWWWW | 853, 857 | Seven live Monika lookups in 852 and one in 853. The prayer in 857 addresses Brother. |

The [checker](../tools/juniper_names.py) compares the typed field including the blue preview, the subsequent weapon screen and the eight stored name bytes. It records the name buffer at `7E:D56D`, its byte limit, the call depth, the script cursor before each lookup and the return cursor. It checks the alternative council text markers, compares affected dialogue rows to the font, and requires arrival at the next map. A six-frame sample is used for the earliest captures. Later captures allow twelve frames for windows to finish scrolling. The controller sequence waits at these windows before accepting the next page.

## Separate correction trial

The original edited-name branch omitted commas after the greeting and in the Godwin warning. Two other commas and the final period came from the Japanese font at the start of the next cell. They appeared eight blank pixels after Luna and nine after eight Ws. The [option](../asm/juniper_names.asm) attaches all five punctuation marks to the current name using the existing proportional compositor. It checks depth, bank, event, end and saved cursor. Only the final input byte can advance past the native punctuation. The fallback at `45:10B4` goes to `45:5000`, with the previous fallback retained at `45:5047`. The pen hook at `C6:A26A` changes the edited name’s gap after Guard from two pixels to five. The static words following the name in the escort instruction still start at a 16-pixel cell boundary.

The independent A/B comparison for default Monika changes only the precomputed three cells at `45:0100` and the checksums. A uses five blank pixels after Guard. B uses six. The entire JulianA trace and all frame pixels outside the name must match. Two edited-name frames use five pixels as a reference. The HTML magnifies original frames in the browser and links directly to each full PNG.

## Results and limits

- On `c13edf69`, all eight original routes and two Monika correction runs on `d2354ff1` passed. The ten replays checked 234 live substitutions, 80 camp frames and 20 setup fields. The event and scene transition frames matched between both Monika controls and their trials.
- On `cb569a30`, the same display and substitution checks passed. Correction `e099c387` reached B35, B3A and B3E two frames earlier for Luna as Monika. B35 appeared at 31979 instead of 31981. All events through 857 matched, and all event transitions matched for eight Ws. The paired timing check intentionally rejects the Luna case on this parent. The independent default-name spacing comparison `47971c45` passed.
- These experiments do not establish timing for every edit, save, emulator or input schedule. The expanded option is separate from the standard build.

Run `python3 -B -m unittest tests.test_juniper_names` for the offline tests. With local data, WLA-DX and the Snes9x core, use a new work directory for a fresh recording.

```python
from tools import juniper_names as names, rowan_build
parent = rowan_build.build()
image = names.jm.build(parent, tavern=True, align=True)
root = names.r.WORK / "juniper-name-repeat"
names.replay(root, image)
names.verify(root, image)
names.gallery(root)
new = names.juniper_tavern.expanded(parent)
folder = root / "cb569a30"
names.replay(folder, new)
names.capture(folder/"five", names.default_five(new), "julian", "JulianA")
names.spacing(folder)
names.gallery(folder)
# The strict paired timing test reports the two-frame difference described above.
names.verify(folder, new)
```

## Approved five-pixel spacing and timing

Option A uses **five blank pixels after Guard** for both the default and the live edited name. For the expanded trial call `juniper_names.install(image, align=True)` after the optional Elm camp edits and before the 84C hook. The five-byte call site is `C6:A26A–A26E`. The fallback at `45:5047` remains available to forward to another handler. The aligned code occupies `45:5000–50BD`, including three NOPs before the final return at `45:50BD`. The aligned image from `cb569a30` is `591ee8526503c696807bc9ba9d018606ba5d05a8ee0dce3d5b339f7e136cdf6b`.

The pen routine also runs before the battle exits. Its cycle cost matters even when the text looks identical. Snes9x cold boots with Monika gave the following results.

| NOPs before return | Image prefix | Timing evidence |
| --- | --- | --- |
| 0 | `77e2f16c` | Luna reached B35 on frame 31979, two frames early. |
| 1 | `4f9d54f8` | Luna still reached B35 on frame 31979. The sampled RNG cursor diverged at 36659. |
| 2 | `548d31bf` | Luna matched. With eight Ws, `7E:F4C2` first differed at 28474. B41 appeared at 28478 instead of 28477. |
| 3 | `591ee852` | Both names matched the control for every recorded input and state sample. Luna reached B35 at 31981. Eight Ws reached B41 at 28477. |

The [paired checks](../tools/juniper_names.py) cover 35,810 frames for Luna and 35,900 for eight Ws. The 71,710 pairs matched byte for byte for `7E:F000–F4FF`, `7E:0914–0915` and the next controller input. On the eight-W schedule both sides release A on frames 30032, 30033 and 30662 so the earlier end of the punctuation run cannot advance the dialogue prematurely. Events, maps, coordinates, actor and name also matched frame by frame, including a third pair with JulianA. The script cursor can differ while consuming punctuation. Its live substitutions and return addresses are verified separately. These are paired checks on the specified parent and input schedules. A new combination needs its own replay.

- [Default Monika after Guard](../work/juniper-names/aligned/trial/julian/JulianA/423167.png)
- [Luna after Guard](../work/juniper-names/aligned/trial/monika/Luna/423167.png)
- [Eight Ws after Guard](../work/juniper-names/aligned/trial/monika/WWWWWWWW/423167.png)
- [Restored greeting comma](../work/juniper-names/aligned/trial/monika/Luna/420063.png)
- [Restored Godwin comma](../work/juniper-names/aligned/trial/monika/WWWWWWWW/420549.png)

```python
from tools import juniper_names as names, rowan_build
base = names.juniper_tavern.expanded(rowan_build.build())
folder = names.r.WORK / "juniper-names-repeat-aligned"
names.replay_aligned(folder, base)
checks = names.verify_aligned(folder, base)
assert sum(case.get("matched_frames", 0) for case in checks) == 71710
```

For later keyboard builds that materialize the English default on the first deletion, `keys(hero, text, creation_delete=True)` schedules enough presses to clear that English name and keeps the original confirmation frame. The captures above use the older keyboard. See the [fast deletion check](creation-fast.md) for the later keyboard.
