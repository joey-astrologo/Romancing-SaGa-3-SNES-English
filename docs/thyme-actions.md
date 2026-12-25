# Five party action titles

[Controller screenshots](../work/thyme-actions/index.html) · [Verification results](../work/thyme-actions/results.json) · [Builder](../tools/thyme_actions.py) · [Assembly](../asm/thyme_actions.asm)

These five upper-right titles occur on the ordinary Thomas and Khalid routes. They use the exact names from the supplied English Steam skill records. The builder requires matching Japanese text on both platforms and the original ten-byte SFC records. None of these names is a spoken announcement. The earlier enemy Feint at FD:34CC uses a different record and retains its existing placements.

| Route | Display frames | SFC | Steam slot | Name | Position | Interior | Left / right |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thomas | 13,995–14,028 | 失礼剣 · FD:2874 | 18 | Brusque Slice | 155B | 80 | 3 / 8 |
| Thomas | 15,549–15,582 | かすみ二段 · FD:286A | 17 | Artful Slash | 155B | 80 | 9 / 10 |
| Thomas | 52,496–52,529 | イド・ブレイク · FD:2CE8 | 132 | Id Break | 153D | 104 | 30 / 31 |
| Khalid | 57,597–57,630 | フェイント · FD:2B62 | 93 | Feint | 154C | 80 | 28 / 28 |
| Khalid | 67,119–67,152 | みね打ち · FD:2950 | 40 | Blunt Strike | 155B | 80 | 9 / 10 |

The margin measurements count pixels to the first and last white letters, excluding the dark outline. Brusque Slice and Blunt Strike need five cells to keep the outline and word spacing intact. Their right edges stay fixed. The other panels keep their native extent. Id Break has seven nominal cells, but the rightmost eight pixels already contain its border. A rejected first trial overwrote that border. The revised trial centers the word within the remaining 104 pixels and copies the original border tile back into the transfer. Tests check the exact two rows and forbid changes beyond the Japanese lettering area in all 34 frames.

## Cartridge scope

The standalone comparison uses synchronized Basil `7207fcf81dca9d0ee08c0ca7975b14c381a9eb5ea42168809e8474e30194d890` and trial `42e580356ee5f0a984a91c2479319afc0a2db498af7338acb07b1a4ca4f91a0e`. The new code and graphics fit in 5E:DB00–E9FF. The builder checks the original mirror, prior references, the border strips, and the bytes around every hook. It routes the existing FA:5E1C and 5E:62DF fallback jumps through exact bank, source, actor, origin and width checks. The comparison at FA:5E6A also admits Id Break. Failed checks return to FE:AADA.

The right-alignment path uses FA:581C for its long jump. The two wider cases return five cells. This moves the left edge by 32 pixels for Brusque Slice and 16 for Blunt Strike. The other cases use the existing width logic. The reader preserves the original Y return and uses separate delays measured at all five real draws. The new graphics do not cover the same techniques in unverified positions.

## Checks

- The Snes9x comparison records every controller input, actor, battle state and action on the existing Thomas and Khalid routes. It checks 137,415 Thomas field samples, all thirteen later victory times, party, positions and the final 2,620 aurums. Khalid's 24,851 field records agree on all gameplay columns. The palace comparison also checks each of its 6,684 compressed battle records against the matching screen and memory samples where Blunt Strike appears.
- The validator checks all 7,620 sampled screenshots and full RAM packets. Exactly 170 pictures change, each within the expected panel. For each name it measures the entire white mask and dark outline on the representative frame. It compares all 2,031 Thomas and 1,732 Khalid changed RAM packets against the permitted drawing scratch, stack, tiles and widened-window horizontal offsets. All return to identical RAM. Three Thomas and two Khalid interrupt samples show different intermediate text cursors and return addresses.
- The [Mesen driver](../tests/mesen/thyme_actions.lua) substitutes the observed source and actor only around rendering and alignment on seven assisted Defend replays. Each checks three titles, 2,800 combat samples, the complete transfer and the recorded registers. The first two slots retain the enemy Feint and Bite panels. The third covers the five new positions, the earlier Knee Split and a wrong-actor Brusque Slice fallback. The fallback keeps the Japanese text. The timing records below give trial minus control in master clocks. Blunt Strike briefly crosses a scanline at the first hook. All finish on the same frame and scanline as their controls. Untested actor combinations could have other timing costs.

| Assisted third draw | After text at C2:CC7C | After alignment at C2:CCA4 |
| --- | ---: | ---: |
| Brusque Slice | −370 | 0 |
| Artful Slash | −130 | +44 |
| Id Break | +6 | +6 |
| Feint | −178 | −4 |
| Blunt Strike | −386 | 0 |
| Knee Split | 0 | 0 |
| Wrong actor | +496 | +820 |

## Reproduction

Use a fresh directory for recording. Skip the replay call to verify existing captures.

```python
from tools import thyme_actions as q
base = q.parent()
trial = q.apply(base)
q.replay(root, base, trial)
print(q.verify(root, base, trial, write=True))
```

The test command is `python3 -B -m unittest discover -s tests -p test_thyme_actions.py`.

## Combined Thyme comparison

[Combined gallery](../work/thyme/trial/combat/index.html) · [Combined results](../work/thyme/trial/combat/results.json)

The integrated control `0e05112815a7ca8fb595c1e20b7703997eff279f9aeaeecd75b0ee0bedb6c9db` and trial `403d830cbf73b759334cdc7f696316fbf5ad5436ed015463e89898baccd23586` both include the revised kitchen event, castle dialogue and menu. They differ only by the five action edits and the resulting checksum. Both use the [kitchen tape](../tools/thyme_kitchen.py) when event 84B points to 53:8400. Within frames 6,899–7,172 the verifier requires the nine four-frame A presses, with no other input changes from the synchronized Basil replay.

Across all 4,150 sampled Thomas frames, the sole difference between each integrated cartridge and its standalone counterpart in WRAM is E47E, which holds 06 instead of 04. This is common to both sides of the integrated replay. The verifier checks a second full digest for that schedule and requires the same ordered list of differing frame, address, old value and new value as in the standalone pair. Both routes reproduce the standalone video hashes, positions, combat outcomes, party data, and incoming CPU snapshots before all five actions.

```python
from tools import thyme as t, thyme_actions as q
root = t.FINAL / "combat"
control = (t.FINAL / "no_battle.sfc").read_bytes()
trial = t.read()
print(q.verify(root, control, trial))
```
