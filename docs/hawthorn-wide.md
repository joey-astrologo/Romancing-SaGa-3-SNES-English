# Six wider spells on Hawthorn

[Before and after gallery](../work/hawthorn-wide/pair/index.html) · [Recorded checks](../work/hawthorn-wide/pair/results.json) · [Spell layouts](laurel-wide.md) · [Hawthorn](hawthorn.md)

The private Hawthorn overlay adds the six remaining names to Thomas’s tested first command slot. Dragon's Descent, Hypergravity, Ray of Hope, Parhelion, Lunar Mirror and Glamor Glow retain their Steam spelling and three clear pixels before the exclamation mark.

**Hypergravity** uses a five-cell command and four-cell announcement. Its 67 pixels of lettering leave eight pixels on the left and nine on the right after the punctuation. It costs nine MP. The assisted replay goes from 99 to 90 and the opening six-MP and zero-MP commands are disabled. All five other announcements center exactly.

## Captures

The 18 pairs use identical controller inputs and the [same fixtures](laurel-wide.md) as the isolated layout trial. Each case substitutes the spell list temporarily. The six announcement examples set Thomas to 99 MP and both enemies to 999 HP. With opening stats, Glamor Glow also casts from six MP and Lunar Mirror is available but the battle ends first. This establishes the first slot in this formation. Natural acquisition, other casters and later spell rows still need coverage.

* All 19,610 paired actor and random-cursor samples match. Both sides also match the corresponding isolated layout capture for actor bytes, command and speech tile staging, 612 video samples and spell outcomes.
* All 31,559 display-brightness writes match by frame, scanline, blanking state and value. The largest horizontal timing difference within vertical blank is 40 master clocks.
* Ordinary Squall matches the Hawthorn combat and event traces. The Water of Life replay matches the command lettering, announcement, battle data and action frames. Two command screenshots show different previously recorded animation phases. Both full images are pinned. Four draw probes move between 20 clocks earlier and 286 clocks later within their original frames.
* The Snes9x replay from power-on matches Hawthorn on all 21,052 field rows, including the full WRAM hashes, and all 6,684 throne-battle frames. The compressed battle stream, entry checkpoint and approach traces are byte-identical to Hawthorn. Compared separately with the original Laurel reference, the existing 85 temporary byte differences over 29 frames remain unchanged. Victory still returns on frame 71,860.

## Why the first overlay failed

The unmodified six-spell overlay kept Hawthorn’s actor check but extended the speech width calculation on unrelated records. The first changed state appeared at frame 59,455 near FD:28EC. A replay from the throne checkpoint also differed near FD:2BD0. Restoring the old speech-width branch alone cleared the checkpoint discrepancy.

The retained version uses the FD result from the table-name routine at C2:0690 to select the speech path at EA:0FD0. The earlier Doppelslasher and Water of Life checks still have priority. Other records below FD:2EA0 reach the stock measurement directly. The revised exit preserves the one-byte stack slot for the existing handlers. FE:B585 reloads the accumulator immediately. The verifier pins the changed temporary value at that instruction as well as each subsequent timing offset. The Doppelslasher position check moves intact into reserved padding at 5B:DF80. Its own assisted boss encounters have not been rerun on this cartridge.

The original Hawthorn actor dispatch at EA:0F69, delay and check at 5B:A3E8 are unchanged. The source image and all six-spell write regions are guarded before merging. No further free space is claimed outside the earlier trial’s code and padding.

## Reproduce

The parent is `4a032320cf440bfb4d5dc188ae6453dd23a159f7ebefc5bd3da99b92d8faffab`. The trial is `4378578c61a385b25eb64fedef08d93d93952bf11376aa7fa94e9938167a74f4`. The initial overlay `1681f44c…` is a rejected intermediate.

Run `python3 -B -m unittest tests.test_hawthorn_wide tests.test_laurel_wide`. The replay checks require the private Hawthorn, Laurel and centered spell recordings.

```python
from tools import hawthorn_wide as m

base = m.CART.read_bytes()
trial = m.apply(base)
print(m.verify(m.PAIR, base, trial)["throne"])
m.gallery(m.PAIR, base, trial)
```

For a fresh run, choose a new folder under `work/hawthorn-wide`, call `m.capture(folder, base, trial)`, then `m.gallery(folder, base, trial)`. The gallery rechecks both the throne and spell captures.
