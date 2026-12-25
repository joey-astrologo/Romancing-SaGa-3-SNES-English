# Castle Leonid on Snow

[Entrance comparison](../work/snow-leonid/gate.html) · [Thomas route](thomas-pidona.md)

## Entrance, event 4D8

Steam 45561 starts on the second line and ends with one pause. The original bytes at FB:4AE6 start with the line break and a full-width space. The question reads “Should we go in...?” with the three periods intact.

| Layout | White ink to left and right borders | Verification |
|---|---|---|
| Japanese | 25 and 43 px | Snow |
| A, one original character of indent | 26 and 41 px | From power-on to Pidona |
| B, flush left | 10 and 57 px | Entrance only, from a saved approach |
| C, centered | 34 and 33 px | From power-on to Pidona |

Run `python3 -B -m unittest tests.test_snow_leonid` against the local recordings. To regenerate the two complete gate trials after recording Snow, use the following from the project directory.

```python
from tools import snow_leonid as s

base = s.SOURCE.read_bytes()
s.capture(s.ROOT/'cold', base, shots=tuple(k for k in s.t.SHOTS if 72870<=k<=75669))
for choice in ('A', 'C'):
    image = s.gate(base, choice)
    print(s.gate_info(image))
    s.record_gate(choice)
    print(s.verify_gate(choice))
s.gate_gallery()
```

The indented and centered variants replace only event slot 41:1838, the seven marker bits in 54:0550–055F, the script inside 53:2A80–2AFF and the checksums. Guards check the original Japanese event, unused slot, marker bytes, other directory entries, exact mirror and common direct long references in the original and the trial parent. Computed reads can evade a static scan. The high-bank reader studied separately for 4D9 is absent.

In Snes9x the first versions of both layouts reached the correct prompt and entered the castle. They later changed the timing of the encounters on the snowy path. A first showed a position mismatch on the second visit at tick 87355. The revised scripts split part of the existing entry delay into native skips. A uses a 2B 0D hold plus six skips and C uses 2B 0B plus ten. Both use eight visible dispatches, including the blank, and wait on ticks 73019–73207. They consume the same tap, enter 4D9 at 73383 and match every later image in the gate test. The game resumes exact work RAM agreement by tick 74047. The remaining 63,368 hashes match through tick 137414, including the snow battles, cave, reunion, inn and upstairs conversation. The two independent image digests are pinned in `tools.snow_leonid.GATES`.

The pre-existing gate study images A, B and C were captured by loading the same saved approach. The verifier compares the original A and C screenshots to their new power-on captures. Recreating B for visual comparison uses the saved state from the new Japanese recording.

```python
s.capture(s.ROOT/'B', s.gate(base,'B'), s.ROOT/'cold/entry.bin')
```

## The welcome, event 4D9

[Original and English screens, with edited names](../work/snow-leonid/index.html)

The Thomas controller route reaches map 220 from map 21F, enters 4D9 at tick 73383, then calls B4B. That leaves B4B in the event register during the welcome. The final B49 call returns control to the hall. Japanese verification uses the hashes, SFC byte strings and Steam rows in `thomas_pidona.source()`. The script keeps the Steam wording, including “Velcome” in 45591. The spellings and punctuation are reviewable in `snow_leonid.WORDS`.

| Steam record | Function | Live references |
|---|---|---|
| 45591 | Welcome, Hilda and the introduction | Monika, Leonid |
| 45617 | Monika introduces herself | Count, Monika, Loanne |
| 45640, 45655 | How word reached the castle | Podorui |
| 45658 | Request for aid | None |
| 45670, 45708 | Mikhail, the warning and the rooms | Mikhail, Monika |

The Japanese 45617 uses Mikhail’s name where Steam says “the marquis of Loanne.” The Japanese 45658 addresses the count again. Steam omits both references, so those two substitutions are absent in English. The original names in the other eight positions still go through the stock name and place commands. The guard compares the calling bank, depth, event, end, resume address, buffer length and first and last pairs of bytes. The two-character title uses four Japanese bytes.

Monika's three appearances have an additional path through the active player's keyboard spelling. The existing 4F 5C branch selects the original or edited path. Prefix fragments and a second lookup for one or two characters keep the five clear pixels of ordinary word spacing. The period or comma is attached to the name. The tests compare the actual white pixels of the entire row, including punctuation, against a single uninterrupted Bold rendering. The name tests load the saved approach and substitute Monika’s player slot and name at tick 73853. They test the renderer in isolation. Thomas is the only protagonist played all the way to the castle here.

### Choosing the speaker handoff

The Japanese scene has a separate confirmation on each of four 3C speaker changes. At the first change 3C is the only confirmation after Leonid introduces himself. The other three follow an explicit 2C pause. With one tap every 180 frames, the Japanese scene takes 16 taps. The first English attempt placed a 2C before each handoff because the source line ends in a pause symbol. That added a redundant confirmation after Leonid’s name. The preferred variant uses the native 3C for that pause and a 2B 01 hold during the transition. It requires 16 taps and keeps the remaining handoffs intact. The preceding English attempt remains reproducible with `build(base, layout)`.

### Layout and route protection

The script uses the upper half of bank 53 starting at 53:9C00. The preferred end guard is 53:A2C1. The older variant ends at 53:A2C6. The upper-half branch of the existing 53/55 marker dispatcher at 54:2020 goes through a previously empty trampoline at 54:2060. Only bank 53 inside the new event uses the 384-byte marker map at 5D:1100. Both existing lower halves retain their normal dispatch. The new code, pre-rendered name strips, keyboard fragments and tables occupy guarded parts of 5D:1000–17BF, 5D:2980–2DFF and 5D:3380–37FF. Other name callers retain the previous fallback. The selector and marker sweeps exercise 3,072 event slots and 229,379 marker cases, including the older EF path, wrong-bank cases and both halves of banks 53 and 55.

The first English experiments reached the cave prompt on schedule but changed later events at the wolves. The two original command groups beginning with 48 00 03 01 7B moved by 20 and 14 ticks in opposite directions. The English script starts the first group as the final statement in 45640 is drawn. The second group follows the compensating hold at the end of 45670. Both now occur at the original time on the Thomas tape. The preferred version leaves the original 2B 20 exit hold intact. The earlier variant split two ticks of that hold into native skips. No random state, clock or party data is patched.

The full comparison covers 64,545 samples from tick 72870 to 137414 after a power-on approach. It checks the same inputs, map, event, coordinates, random state, play clock and F000–F4FF throughout, plus all 47 existing screenshots from the hall onward. The test checks control flow outside the relocated event. Complete WRAM equality does not hold for 4D9. Exactly 13 bytes differ at ticks 84830 and 109295, in 0170–0176 and six positions in D5B2–D5CC. The tests pin that set separately.

Adding the English cave hint changes timing again. The paired study supplies a seven-tick delay before its first pause and one tick before the second, retaining the original flag transition and final 2B 01. The extra bytes before each pause are `2B 01 4E 01 50 4E 01 50` and `4E 01 50`. The paired controller runs start at the saved approach, so their coverage begins at tick 72870.

### Reproducing the visit comparison

Build `s.preferred(base, 'A')` or `s.preferred(base, 'C')` for the sixteen-press variant. The gallery uses A. Recording the following after the entrance comparison preserves the earlier seventeen-press control, then checks the English and Japanese speaker handoffs at one tap every 180 frames. The native and preferred scenes both return control at tick 76776. The older English scene returns at 76956.

```python
from tools import snow_leonid as s, throne_promise as probe

base = s.SOURCE.read_bytes()
s.record_visit()
probe.probes(s.ROOT/'visit-A', s.build(base))
s.record_preferred()
print(s.verify_visit(native=True))
print(s.verify_reading())
print(s.verify_probes(s.ROOT/'single-A', base, s.preferred(base)))
print(s.gallery())
```

To repeat the paired study, use the local cave builder with its independent 4E1 padding argument. This comparison concerns the gate, the welcome and the cave hint. The later family wording stays at the Snow baseline here.

```python
from tools import anise_road

pad = bytes.fromhex('2b014e01504e0150'), bytes.fromhex('4e0150')
for choice in ('A', 'C'):
    for tag, builder in [('combo-', s.build), ('paired-', s.preferred)]:
        first = builder(base, choice)
        edits = anise_road.event(first, 0x4e1, padding=pad)['edits']
        image = anise_road.clove.s.redwood.yew.join(first, first, edits)
        s.capture(s.ROOT/(tag+choice), image, s.ROOT/'cold/entry.bin',
                  (73140, 73920, 74310, 74700, 75176, 75352, 75418, 75482, 75669, 84000, 109300, s.t.STOP))
```
