# Katarina returns to the Loanne gate

[Controller comparison and input tests](../work/loanne-gate/evidence/index.html) · [Measurements](../work/loanne-gate/evidence/results.json)

This private overlay adds one line on Dogwood `04c3d7f7`. Choosing Loanne immediately after Katarina's audience triggers 494 and then 496. Steam 50768 matches the Japanese bytes uniquely at FB:347F, including the explicit line break and the wait. The English reflows to “I cannot return / here yet!” and contains no name token. The world map label and the dismissal branch for a recruited Katarina are separate.

## Timing and scope

The Snes9x run starts at power on. A selects Loanne at 18,550 and advances the warning at 18,850. Both versions take the same route through the palace, enter 494 at 18,611, begin 496 at 18,778 and reach the wait at 18,804. Both start walking out without another press and enter 43D at 18,869. All player coordinates, activity, event numbers, party digests, RNG samples and scheduled inputs agree across 18,940 samples. All 567 lettering pixels agree with the Bold font in three captures.

Seven additional matched pairs start from the same Snes9x checkpoint at 18,774. A one-frame A press at each of 18,802–18,806 leaves the text up through 18,939. Both 18,807 and 18,850 work on either image. The first accepted press comes three frames after the script reaches the wait. There is no new delay or missed edge relative to Japanese.

The script has nine marked text blocks, a line break and ten native skip instructions. Those skips preserve the twenty original text dispatches. The prefix, wait, dismissal and movement instructions are unchanged. The event cursor and the full WRAM digest differ during the new text. For ten inactive samples after the limit, the cursor retains the new bank with both low word and limit at 0E28. Event 43D immediately restores FB:1C40 and all subsequent script cursors agree. The complete unrelated Khalid trace, boss dump, two checkpoints and 54 PNGs agree byte for byte.

The 494 caller has a separate branch for a companion. An assisted replay temporarily changes the character-state nibble from C to B at 18,777 and restores it at 18,779. Both images show identical Japanese text and both options for Steam 50728, 50735 and 50737. This verifies isolation only. The fixture does not recruit Katarina or select either option. Changing 494 itself would affect other protagonists and needs its own evidence.

## Storage and checks

The trial SHA-256 is `2c4ae3a1ce6b4fbeaa495413be84c099daf23ca7344175bbfbeccd0048ea52e3`. The script occupies 53:63C0–6425. The Caldawing masks end immediately before it. The complete 53:63C0–67FF gap matches the original 13:63C0–67FF copy in both mirrors before writing. The next protected script begins at 53:6800. Only the 496 slot, the script and marker bytes 54:0C79–0C7D change, apart from checksums. Mesen checks all 3,072 selectors and 229,379 dispatch probes.

```sh
python3 -B - <<'PY'
from tools import loanne_gate as gate
base = gate.SOURCE.read_bytes()
trial = gate.build(base)
root = gate.ROOT / "repeat"
gate.record(root, base, trial)
print(gate.write(root, base, trial))
PY
python3 -B -m unittest discover -s tests -p test_loanne_gate.py
```

## Separate Dogwood timing check

The later Dogwood `71da7c38` received a separate comparison against the previous Dogwood `04c3d7f7`. Neither has this gate overlay. `tools.throne_timed.verify()` pins the reference evidence and checks the two cold routes, two assisted direct paths, the nested path and both extended interview paths. All 99 pictures, trace files, core metadata and binary checkpoints match. The assisted probes use the same previous Dogwood checkpoint, which the new cold Khalid route also reproduces exactly. [Timing report](../work/dogwood/timed/palace/results.json)

## Revised Dogwood candidate

The actor timing candidate `a3c5e3d9` is compared with the original Dogwood using the same seven recordings as the separate timing study. It then serves as the control for the [combined gate comparison](../work/dogwood/gate/palace/index.html). The same three overlay regions build `ab737b80`. The two comparisons have separate [actor](../work/dogwood/actor/palace/results.json) and [gate](../work/dogwood/gate/palace/results.json) measurements.

```python
from tools import loanne_gate as gate
base, image = gate.joined()
assert image == gate.build(base, parent=gate.ACTOR)
print(gate.verify_joined())
```

To capture both sets again, pass two unused directories to `gate.record_joined(control, trial)` and then `gate.verify_joined(control, trial)`.
