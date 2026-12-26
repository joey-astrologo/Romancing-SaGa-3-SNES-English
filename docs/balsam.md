# Balsam • Broadsword in the cave

[Open the private comparison](../work/balsam/ten/index.html) for original and translated frames. The panel appears in Julian’s approach to Monika on map 135 when he turns towards the flame. The normal approach uses a controller checkpoint at 140864, no memory changes. Local Steam item slot 9 matches the eight-byte Japanese ブロードソード at FD:02C8 exactly. The title is **Broadsword**.

The seven-cell weapon field has a fixed right border. Two 224-byte transfers at 8A30 and 8C30 keep that border intact. At frame 145800 the inner span runs from x30 to x135. Bold ink runs from x33 to x93, leaving 3 clear pixels left and 42 right. The weapon stays left-aligned with Parry. Keep this spacing for the final list review.

## Integration and evidence

Use `tools.balsam_ten.apply(base)` or `edits(base)`. On Purslane e87d14f2 the result is `a27bd7de88b000b8855636de822ac365e15f315d005780cd6b3506e287309a49`. On Tamarind 64b0a1b4 the same overlay produces `385ebdeb65f59c9ee5ee2d692c799a6478b30354866841486e27710432e239f9`.

```python
from tools import balsam_ten as t
base = t.b.parent.read()
trial = t.apply(base)
root = t.b.ROOT / 'recheck'
t.record(root, base, trial)
t.assisted(root, base, trial)
t.b.earlier(root, trial)
t.e.journey(root / 'long', trial)
t.extension(root / 'extended', trial)
assert t.extended(root / 'extended', trial) == (66609, 60)
result = t.publish(root, base, trial, long=root / 'long', earlier=True)
assert result == t.verify(root, base, trial, long=root / 'long', earlier=True)
assert t.render(root, result) == (root / 'index.html').read_text()
```

For combined runs pass the shared `repair/long` capture as `long` and omit the separate earlier campaign when it runs in the parent suite. The 137,415-frame check is mandatory. `python3 -B -m unittest tests.test_balsam tests.test_balsam_exact` covers the retained candidates and counterexamples.

## Why the first attempts were set aside

The older `tools.balsam` experiment predates Purslane’s palace-safe reader and uses incompatible storage. On Purslane, `tools.balsam_rail.apply` produced dde77213. Its two-clock difference after B accumulated on rapid inputs. Replacing five branches by three no-ops and three branches restored agreement in Julian’s test on 1e700700. Thomas’s bow exposed a second problem with that version. FD:0498 entered the caller at FE:AADA ten clocks late. The first difference in the controller trace at 56,296 was an interrupt stack change. The party first changed at 58,500 and the random cursor at 58,521.

`tools.balsam_exact.apply` restored the older fallbacks. Its a7b4ae88 trial matched Thomas but left a four-clock shift in Julian’s CPU samples. `tools.balsam_exact.diagnostic()` checks this case, including unchanged rendered video and outcomes. The final timing moves three iterations of the Broadsword delay into a sequence of ten no-ops. Active Mesen exit readings remain unchanged, and Julian’s post-render Snes9x samples agree again.

## Final checks

* The cold Thomas route matches Purslane for 137,415 frames, including all four pictures and three RAM dumps. A separate continuation overlaps this recording at frame 103,162. All 66,609 samples through 169,770 match, together with 60 pictures, the complete 153,960 state and both WRAM checkpoints. Six extra assisted seven-cell cases match at every probe, including FE:AADA when reached. The seventh tests the English hit.
* Snes9x covers 4,936 approach samples and three branches from a matching pre-menu checkpoint at 145680. All 1,643 battle frame pairs agree outside the name, including all clipped movements. The 461 changed frames comprise 278 on the slow list, 135 on rapid inputs and 48 on the attack. The controller path switches to Longsword, then to the unarmed commands, then back. Punch and its companion skill remain Japanese in this trial.
* The inputs, party, money, clock and RNG agree. The six CPU samples during the initial draw differ at 145769–145774. All subsequent sampled CPU states agree. The nominal-speed and 16-frame shortcut tests both restore Broadsword after B. The strike branch has identical whole WRAM from 145837 through the same defeat at 146365 and return to B41 at 146366.
* All eleven earlier controller comparisons agree, including Khalid, Jasmine, all five Narcissus positions and the extended 5,827-frame third position.
* Mesen probes deliberately substitute individual draw requests. Of 69 initial and 90 restore requests, four in each draw the name and all 151 others retain their exact buffers. The active initial return moves by +6 then −2 master clocks, the active restore by −2. Initial nonmatches keep their original clocks. A few assisted restore nonmatches move within the scanline by 116 to 590 clocks. Frame, scanline, register, pointer and stack comparisons remain exact at the return points. The B4A palace calls, including Moulin Rouge which shares the low byte C8, match in full. See [the timing table](../work/balsam/ten/results.json) for each case.

## Reader boundaries

Initial dispatch changes four bytes at 68:C2A8 and copies the previous width fallback to ED:7086. Restoration changes three bytes at 68:711F after the palace lookup. Only FD:02C8, row zero, origin 0404, seven cells and an eight-byte name qualify. The separate B3C and B4A readers retain priority. The payload uses guarded FF padding at ED:7048–70BF and clean mirrors at 68:9B70–9BFF, 68:C700–C78F, 6D:4780–485F and 6E:7410–74EF. The builder checks source bytes, prior readers, event directory overlap and literal pointers into every byte of the reserved areas.
