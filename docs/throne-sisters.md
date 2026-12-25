# Ellen and Sarah at the Loanne audience

[Before and after](../work/throne-sisters/evidence/index.html) · [Measurements](../work/throne-sisters/evidence/results.json) · [Julian’s preceding reply](throne-julian.md)

The default parent is guarded Sycamore with the two approved longer exchanges. All four combinations of the earlier timers build independently. The four new records match one continuous Japanese sequence at FC:CBCE, including the intervening windows, portraits and waits. The trial retains Steam’s words and punctuation.

| Steam | Speaker | Text |
|---|---|---|
| 71655 | Monika | Miss Ellen, I cannot thank you enough. |
| 71663 | Ellen | You kiddin'? I had a blast, Lady Monika. |
| 71675 | Monika | Miss Sarah, thank you so much. |
| 71683 | Sarah | Oh... Um... You're welcome. |

All three titles use live name lookups and a five-pixel gap. The first 16-pixel cell holds the beginning of “Miss” or “Lady”. The following cell finishes that title and begins the name. One- and two-letter keyboard names can need a continuation cell for a letter or punctuation. A guarded second lookup supplies it. The regular names and longer keyboard edits skip this lookup. The code preserves the earlier one-letter Sarah path and Julian’s relocated masks.

## Timing

The first draft of the English dialogue finished five frames early. Sarah’s next box opened one eight-pixel cell farther right. Five skips of the same kind already used in Thomas’s reply restore the original timing, including the original start of Sarah’s window. Each skip uses `4E 01` over a single `50` byte. No timer argument or button changed in these two exchanges.

| Default controller runs | Japanese | English |
|---|---:|---:|
| Ellen lookup | 73,466 | 73,467 |
| Monika lookup | 73,486 | 73,496 |
| Ellen completes her reply | 73,508 | 73,508 |
| Sarah lookup | 73,678 | 73,679 |
| Sarah completes her reply | 73,707 | 73,707 |
| Next manual pause | 73,977 | 73,977 |
| Tap advances the scene | 74,000 | 74,000 |

The two holds are 128 and 132 frames. The English text is still subject to these automatic timers. The next independent exchange begins with Katarina at Steam 71694. That exchange and the reward remain in Japanese.

Two Snes9x runs from power-on matched on all 6,684 recorded boss callbacks. All 23,451 field records agree on event, map, position, activity, party, player name and random cursor. The comparison checks every surrounding screenshot, including Julian’s reply, and normalizes the changed script cursor and limit when checking 1,373 subsequent samples. The full WRAM hash is allowed to differ in the translated scene.

Eighteen **paired assisted tests** restore the audience checkpoint on the parent and trial. They set the player slot to Ellen, Monika or Sarah and the keyboard name to I, W, Jo, WW, Luna or eight W’s. Foreground pixels in both windows and the three title gaps are checked directly. The top and bottom border bands match the corresponding parent in every pair. With eight W’s for Ellen or Monika the upper Sarah box opens at x=64 instead of x=72 in both versions. This is original movement while the name draws. Shorter edits can also change the frame at which text finishes. The tests stop partway through Sarah’s hold. They do not establish natural progression for every hero or behavior with legacy edited kana.

## Reproduction

Parent SHA-256 `5cc92e4d02c1cca8406da120ea81bfe2ad9a26a50119a8ca9ac3a214c4fcc694`. Output SHA-256 `fd7cdcfd5870c33faebd2a1b4e204089785592e81e1292c0c8a2cd289d0a580c`.

```sh
python3 -B -m unittest discover -s tests -p 'test_throne*.py'
python3 -B - <<'PY'
from tools import throne_sisters as s
base = s.SOURCE.read_bytes()
image = s.build(base)
assert s.r.sha(image) == s.SHA
print(s.verify(s.ROOT / "evidence", base, image)["routing"])
PY
```

A fresh run uses `s.record(root, base, image)` then `s.write(root, base, image)` in a new folder. Only the BB schedule has full playthrough evidence. AA, AB and BA retain the earlier timer bytes and have guarded build tests.

The new part starts at 55:55AD, rejoins the original tail at 55:569B and ends at 55:5A90 exclusive. It adds 39 entries to bank 55’s bitmap at 54:1AB5–1AD2. The three local redirects reuse the existing B59 guard. The new table rows begin at 55:626C. Code, continuation data and masks use 55:6D00–72BF, including unused gaps. Sycamore’s keyboard clear routine at 55:6A40 and Julian’s masks at 55:6C00 are unchanged. All 3,072 event lookups and 229,379 dispatch cases passed, including the 1,662 existing bank 53 and 206 bank 55 markers.
