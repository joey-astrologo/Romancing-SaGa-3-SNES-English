# Khalid's thought after the Caldawing battle

[Comparison gallery](../work/yew-caldawing/evidence/index.html) · [Measurements](../work/yew-caldawing/evidence/results.json) · [Builder and replays](../tools/yew_caldawing.py) · [Monster reader](../asm/yew_caldawing.asm) · [Tests](../tests/test_yew_caldawing.py)

This private 8 MiB trial adds the last Khalid branch to Yew Rumors. It retains the original monster lookup, the shared call to event `850` and the return to `FC:2462`. It leaves the optional `85D` Sitrep in Japanese.

| Image | SHA-256 |
|---|---|
| Yew Rumors | `fa70cb2167cc15701b410a862de73318e36ae91c9d28d38fee4334fbdce96012` |
| Caldawing | `bf706fc0023956bad5b7a1252ab0c8a9aee43cf86bcf8b2b0350bf930d77e3bd` |

## Source and layout

Steam 60840 matches the Japanese SFC caller at `FC:2509` and the opening punctuation of `850`. The game sets slot `10` to enemy `DF` (223) with `40 10 DF`, then expands it with `4F 12 10`. The seven bytes in `7E:D56D–D573` are `CB AA D5 84 83 AE CD`. The enemy table and the Steam cells agree on ガルダウイング and Caldawing. Steam 60829 matches the remainder of `850` and the original tail of `851`. The Japanese portions are checked by re-encoding the local text and comparing it to those ROM spans.

| Steam | Fresh text at each stop |
|---|---|
| 60840 | Never thought I'd see a Caldawing in a place like this... |
| 60829 | Those rumors about the Abyss Gates opening |
| 60829 | after the Rise of Morastrum. |
| 60829 | There might be some truth in them after all. |

The trial preserves Steam's punctuation, including the period after “Morastrum.” Each advance scrolls the window by two rows. The verifier compares the entire foreground, including the one retained row, on every stop. The four pages have 1,279, 1,298, 1,188 and 1,272 foreground pixels. The space between “Caldawing” and “in” measures five blank pixels.

## What changed

The event selector directs only `851` to `53:5800`, ending at `53:58E4` exclusive. Seven blocks and the first wait occupy Khalid's existing 35 bytes at `53:5471–5493`. The final block of that row executes on return to `851`. The shared gender branches and the existing end of `850` stay in place. Two native empty `46` commands before returning to the enclosing event preserve the army timing in the tested campaign.

The first reader prototype added cycles to unrelated second-depth name lookups. Ellen's camp exit moved one frame. The final version leaves the FC and 42 paths in place. Only a missed FC check at `FA:5B41` branches to a new jump at `FA:5B04`. The reader at `53:6000` requires saved bank 53, event 851, the correct return cursor and limit, all seven bytes and a valid draw offset. These seven draws use seven Bold masks at `53:6200–63BF`. Other requests continue to `FA:5B90`.

The builder rejects the wrong parent, occupied bitmap or selector space, changed assembly bytes and changed source text. Tests restore the Yew Rumors image from the exact permitted regions. Mesen probes checked 3,072 selector entries and 229,379 routing samples. The 52 added marker bits bring the bank total to 1,427.

## Input schedules and limits

Two pairs of Snes9x recordings start from power-on as Khalid. The English script has two additional pauses. Both versions receive the first and final presses on the same frames. English receives two further presses for the intervening pages. Each A tap lasts two frames.

| Schedule | Control advances | English advances | Checked through |
|---|---|---|---|
| Campaign | 22,850 and 22,925 | 22,850, 22,876, 22,896 and 22,925 | 51,630, after both army battles |
| Reading | 23,010 and 23,550 | 23,010, 23,190, 23,370 and 23,550 | 23,900, in event `852` |

The campaign is a fast input test. Its last press is five frames later than the older two-stop Yew Rumors test. The four translated pauses span frames 22,847–22,850, 22,873–22,876, 22,893–22,896 and 22,920–22,925. All 49,130 field samples agree on map, position, party digest, activity and RNG cursor. Outside the thought, all trace columns agree. Both runs enter `852` on 23,147 and regain control in Loanne at 50,997. All 19,700 whole-WRAM samples across the two army sequences match. The 16 surrounding captures are byte-identical.

The reading pair allows three seconds between English presses. Both reach camp with the same state at each recorded field sample after the thought. Its recordings end there. No result here guarantees identical combat for other press schedules. During development, letting the last press slip to 22,950 while retaining the old fixed combat inputs resulted in a lost battle. Another earlier reader changed the army simulation despite the same final advance. Those experiments are excluded from the checked image.

## Other Sinon openings

Julian, Ellen, Sarah, Monika and Thomas all use the other branch of event `850`. The candidate matches the Yew Rumors traces, compressed states and all 189 PNGs byte for byte. Each route reaches camp and exits through `B3E`. Julian uses his default name. The other four use Luna through the keyboard.

Thomas needed a different route around the forest encounters. A checkpoint helped find the controller schedule. Both final runs start from power-on. After the normal 61-frame delay the controller waits a further 168 frames before moving, then 88 frames at step 520. This brings Thomas into `84F` at 25,782, back to `FC:2463` at 25,951 and into camp at 26,172. He exits through `B3E` at 29,437.

## Reproduction

With the local translation database, Yew Rumors recordings and emulator tools in place, run the focused suite.

```sh
PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_yew_caldawing.py'
```

For fresh evidence, use a separate directory. The four existing Rumors route recordings serve as controls. Thomas and Khalid both receive fresh paired captures.

```python
from tools import yew_caldawing as c

base = c.SOURCE.read_bytes()
image = c.build(base)
root = c.ROOT / "repeat"
c.replay(root, base, image)
c.write(root, base, image)
```

For a combined image, use `capture(root / "trial", image, candidate=digest)` and `verify_pair(root, candidate=digest)` alongside the matching Yew Rumors campaign control. The optional reading check uses `capture(root / "slow/trial", image, "slow", candidate=digest)` and `slow_pair(root / "slow", candidate=digest)`.
