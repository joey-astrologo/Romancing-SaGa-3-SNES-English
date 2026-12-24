# Pine · orders, the goblin battle and Radom

[Orders](../work/pine/index.html) · [Post-battle conversation](../work/pine-radom/index.html) · [First test record](../work/pine/results.json) · [Joined conversation tests](../work/pine-radom/results.json)

These private 8 MiB trials use the approved Bold typeface. The latest standard playtest is still [Juniper](preview-juniper.md). [Elm](preview-elm.md) remains the console test. Pine retains the provisional Inventory heading, the field and shop page indicators, the updated weapon help, the Sinon scene and compact item quantities. The eight [battle item labels](item-forest.md) remain in a separate trial because of the later encounter differences.

## What was checked

1. [Pine](../tools/pine.py) adds the six [army order messages](army-orders.md) to the inventory control. SHA-256 is `708ef7ecec23d634ee5c574346a451d090a43a58ac0eaa7428a80866173a8f08`. The two controller routes cover all four choices and cancel over 55,014 samples. They check the formation and tactics screens, control return, and the text dispatch for each order.
2. [Pine with Radom](../tools/pine_radom.py) adds the three [post-victory speeches](army-radom.md). SHA-256 is `0f394a500f0cc05f84d7519cb62b0659872916cea8d3b611287d93cb335470d5`. The game switches to English after the battle at FC:3106. This keeps the army entry at its original address. During the 7,099 recorded battle frames, every byte of work RAM matched. The route keeps the live Godwin lookup and resumes camp at frame 38,448. There are four English waits and five Japanese waits. The meaning of 61940 is flagged in the [editing log](editorial.md).
3. Each image matched the inventory control on all eight [forest routes](item-forest.md), including 2,570 frames after the return from battle. That is 54,517 state samples, 104 screenshots and 40 full work RAM snapshots per image. These cases supply test equipment before combat. They cover the original item action renderer here.
4. Pine passed 12 cold boots, nine writes, 27 reloads, six imports, a controller overwrite sequence and six restarts with three occupied files. Its event sweep checked 3,072 slots and 473,605 text positions. The Radom combination repeated the army choices, all event slots and the 229,379 bank 53 checks, with 125 additional English markers. The original Pine save matrix applies only to that first digest.

## Reproduce

Use a fresh directory with `--capture` to repeat the emulator runs. Recheck recorded runs with the following commands.

```sh
python3 -B -m tools.pine --recheck work/pine
python3 -B -m tools.pine_radom --recheck work/pine-radom
python3 -B -m unittest discover -s tests -p 'test_pine*.py'
```
