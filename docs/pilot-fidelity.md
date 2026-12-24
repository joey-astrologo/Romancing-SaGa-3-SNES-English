# Opening dialogue and choice fidelity

[Inspect the comparison](../work/pilot-fidelity/index.html) · [Machine-readable results](../work/pilot-fidelity/results.json) · [Reader](../tools/pilot_fidelity.py)

The four early events in `batch.PILOT` contribute 22 distinct Steam English text IDs outside the later script counter. On Rowan `8f3339f39e01…`, 18 match, four differ, and none are unresolved. The separate wait `59701` contains no text. These counts include both options in Katarina’s choice. They count line `59720` once after comparing Thomas’s branch and the five routes that use Tom.

| Event | Text IDs | Matching wording | Changed IDs |
|---|---:|---:|---|
| `401` | 3 | 3 | — |
| `846` | 7 | 7 | — |
| `849` | 1 | 1 | — |
| `84A` | 11 | 7 | `59803`, `59818`, `59872`, `59891` |

Thomas’s question and follow-up (`59803`) were shortened for the nine-column window. The kitchen request (`59818`) was rephrased during the automatic walk. The invitation (`59872`) restores Loanne and uses two pauses where Steam English has three. Ellen’s reply (`59891`) addresses Julian by his live name. Steam English includes neither of these last two substitutions. All four entries are flagged for review.

The reader compares the raw English cells in the local message database with the strings used by the installed event compilers. It rebuilds the pilot, checks the English image digest, selector, event extents and bytes, the 44 original Bold widths and masks, and the original name assets. It checks the Japanese instruction mapping, including the separately mapped ride at `849`. A changed payload or an unexpected directive stops the comparison.

“Match” preserves punctuation and case and collapses whitespace, line breaks and wait boundaries. Name and place tokens resolve to their English defaults for this comparison. The report shows Steam cells and the SFC rows separately so layout, timing and dynamic substitutions remain reviewable. For example, `59594` advances automatically on SFC. This is a static wording check and makes no claim that character input, pacing or screenshots are identical.

```sh
python3 -B -m tools.pilot_fidelity
python3 -B -m unittest tests.test_pilot_fidelity
```

`audit(trial)` reads a build tuple. `write(trial)` also produces the two local review files. Neither exports a cartridge.
