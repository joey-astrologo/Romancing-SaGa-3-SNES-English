# Two event pools in ExHiROM

The [Birch experiment](../tools/birch_expansion.py) runs 32 translated events in a private 8 MiB cartridge. The playable preview remains 4 MiB. The original pool locations become empty in the experiment only.

| Original pool | ExHiROM destination | Events | Script bytes | English markers | Recorded tile buffers |
| --- | --- | ---: | ---: | ---: | ---: |
| E1:6000–7FFF | 42:6000–7FFF | 16 | 8,037 | 430 | 184 |
| EF:6000–7FFF | 43:6000–7FFF | 16 | 8,011 | 347 | 155 |
| Total | | 32 | 16,048 | 777 | 339 |

## What changes

The [Willow experiment](willow-expansion.md) already moved E1 into bank 42. Birch keeps its [direct event table](event-direct.md), including the extra NOP on a successful lookup. Each second-pool event moves to the same low address in bank 43. Only the bank byte of its five-byte table slot changes. The trial copies the script bytes verbatim, fills the original area with FF and recomputes both header checksums.

At ED:FE0B the marker reader compares the current script bank with 43 in place of EF. This reuses the third 1 KiB page of the existing bitmap at ED:F800 and keeps the same instruction sequence. The reader also consults an overflow bitmap outside 6000–7FFF. Any active markers in EF:8800–8DFF would be misdirected by this change, so the builder rejects that layout. The independent E1:AA00 and ED:5C00 overflow paths remain in place.

Two notable routes exercise returns between banks.

- In `follow54E`, the native event 54D returns to 43:65CD on frame 7863. Both the active program counter and the caller saved during the nested event are checked.
- In `follow636`, Robin's first event stays at E1:AA00. After control returns to the game, the interpreter selects event 637 at 43:761D on frame 14647. The comparison covers all 21 page buffers and the 14 relocated markers in event 637.

## Reproduction and limits

Run `python3 -B -m unittest discover -s tests -p test_birch_expansion.py` with local sources and WLA-DX. The six tests pin the separate Willow-based trial, direct table, untouched mirror tails and both checksums. They reject stale script bytes, occupied destinations, incorrect marker routing and changes to saved return addresses or timing.

The following runs the [linked event fixtures](../tests/mesen/linked.lua) and the three libretro cores again on the verified Willow parent. Use a new folder and the matching 4 MiB reference recordings.

```python
from tools import birch_expansion as expansion, regression as r, willow_build

trial = willow_build.build()
expected = trial[2]["sha256"]
folder = r.WORK / "birch-expansion-recheck"
expansion.capture(folder, trial, expected)
print(expansion.verify(folder, trial, r.WORK / "willow5", expected, "willow"))
```

The [first marker sweep](../tests/mesen/event_bank.lua) exercises 73,730 cursor positions. The [second sweep](../tests/mesen/birch-markers.lua) adds all 65,536 low words of bank 43, 8,192 checks in excluded mode 16 and 8,192 negative controls at the former EF locations. The two sweeps cover 155,650 positions. The [selector probe](../tests/mesen/selector.lua) checks the real table and a second synthetic table with all 3,072 slots filled. Neither sweep executes synthetic event bodies.

The 32 route comparisons check event selection, calls, saved returns, window steps, English markers and page data against the 4 MiB control. The timed AF5 windows have three scheduled captures and no button-prompt page buffers. AF5 contributes its window trace and capture times to the comparison. The separate field, save and reload checks compare all 57 images on Snes9x, bsnes and bsnes2014 Accuracy, together with the core states and save bytes.

The [standalone Willow results](../work/birch-expansion/full/results.json) record 10,473 calls and 92,684 window entries. All 777 moved markers were reached. Both selector runs required one probe per event number and all 57 field, save and reload images matched. The separate trial's SHA-256 is `a74cc0dadd35b7d1f66a0f6fc955dbffb6d86f944facb02205bc87a7155c2415`.

The [Birch replay](../work/birch2/expanded/) passed the same checks and counts against its own 4 MiB reference. See the [54E return log](../work/birch2/expanded/follow54E/calls.tsv) and [636 to 637 handoff](../work/birch2/expanded/follow636/trace.tsv). The expanded Birch trial's SHA-256 is `65661c22cb84875385634c78022c7705e8b3177410c00e8570043772f9438c78`.

These tests exercise the recorded paths. The capacity of a complete translated script set, the remaining ED pool, use of the EF overflow region and physical hardware still need separate validation.
