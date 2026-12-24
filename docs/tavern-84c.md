# Monika arrives in Sinon · Steam 84C and 84D

[Side-by-side gallery](../work/tavern-84c/index.html) · [Standalone results](../work/tavern-84c/b66779c1/results.json) · [Elm results](../work/tavern-84c/4b72b4b6/results.json) · [Forest regression](../work/tavern-84c/forest.json)

This independent 8 MiB trial covers the six tavern openings from the exhausted visitor’s request for a horse through the party’s first instructions in the forest. The parent already translated ten sections. The trial reads **47 dialogue groups** from Steam’s 55 records at lines 60052–60703. Two records are empty and six are conditional fragments or pauses. The [compiler](../tools/tavern_84c.py) preserves the wording and punctuation, reflows the text and chooses the appropriate live names. It retains all 61 stops on each route, compared with 58 in the parent.

## What changes on screen

- Julian introduces himself by his given name when he is the player. As an NPC he says “Julian Nord.” Ellen and Thomas also have distinct player and NPC introductions. The familiar “Tom!” becomes the live full name on Thomas’s own route. All four original actor checks remain.
- Monika follows event 84D in the forest. The other five heroes see 60682. Khalid speaks from the other side of the window when he is the player. Both positions are checked.
- The Steam text uses the current names and place references. The compiler preserves the original invocation of a live token wherever the English cells require one. Japanese-only references disappear where the English sentence omits them. The unusual punctuation of “I need...a horse!” and “&lt;Sigh&gt;...” is preserved.
- A partial glyph block keeps a five-pixel word gap before an edited name. A one- or two-letter name can need another block for punctuation. A second lookup of the same name supplies that block with the pen shifted left, leaving the save data intact. All five tested lengths keep the same prefix on the same row. A name that begins a sentence can be followed by a break to give the rest of the sentence room.

## Controller evidence

Snes9x starts at the title screen. The driver uses ordinary controller presses, waits for the lettering to settle for 14 frames before allowing the next A pulse, and captures each stop 12 frames after the first wait sample. It never writes game state. For each matched pair the verifier compares the pre-event trace, the path into the forest, active actor and entered name, all marker visits, name calls and returns, and the entire visible white lettering against Bold, including previous rows still on screen.

| Base and trial | Actors | Names | Matched pairs | Verified stops |
|---|---:|---:|---:|---:|
| Standalone cb569a30 → b66779c1 | 6 | Default, W, WW, Luna, WWWWWWWW | 30 | 1,830 |
| Elm 9b7f6345 → 4b72b4b6 | Julian and Monika | Same, using the revised B key | 10 | 610 |

The standalone trial checks 26,509 marker visits and 585 live lookups. With this input schedule control returns 150–240 frames earlier. The two scripts have different draw counts and pause placement. These comparisons stop at the idle forest entry.

## Storage and guards

84C occupies 53:0000–161E. 84D follows at 53:161F–173C. Bank 54 reserves the first two 4 KiB marker maps for the lower halves of 53 and 55. The latter stays clear. The marker dispatcher keeps the previous path for even banks and preserves EF overflow. The assembly starts at 54:2000, followed by the return tables and 6,656 mask bytes at 54:3000. Before writing, the builder verifies the previous lower-half mirrors and directory slots. It retains both original scripts unmodified.

The selector uses 4F 5C, an alias of the native no-op at C0:1C8C. Neither the 3,072 native event ranges nor the prior expanded directory contains this pair. The bank 53 dispatch goes through C0:3BEE and four former FF bytes at C0:FEE0. Other banks still reach the native no-op. Both the original and expanded inputs have the same 32-byte padding before the reset entry. A read and execution watch in Mesen covers C0, 40, 00 and 80 mirrors of that padding. Stock through frame 1,000 and the expanded parent through 11,400 retain the 595 positive reset and startup reads and show no access to the slot or the trampoline. The trial adds exactly ten reads of the two slot bytes and ten trampoline entries in Julian’s 84C, all after event entry. This is route-specific evidence.

The keyboard fallback goes through 45:10B4 or, with the additional keyboard changes installed, 45:5047. C6:A26F replaces the clear loop while preserving the earlier C6:A26A hook. The current Elm build uses three NOPs on the previous reader’s fallback to keep the renamed Monika opening aligned.

## Forest timing

[Controller checks](../tools/tavern_84c_forest.py) · [Actual camp results](../work/tavern-84c/actual/results.json)

The field input sequence depends on the text schedule. The 300-frame hold below suppresses A pulses during the final part of the tavern conversation to reach the forest on Elm’s frame. It is a replay setting. The ROM adds no reading delay.

| Route | Both cartridges | Added hold on the trial | B49 | Last event at frame 28,599 |
|---|---|---|---:|---|
| Julian, repeated battles | Standard | 8490–8789 | 9215 | B44 |
| Khalid, repeated battles | Standard | 6960–7259 | 7685 | B44 |
| Julian, war camp | Hold 5940–5999 | 8550–8849 | 9275 | B3E |
| Khalid, war camp | Hold 4410–4469 | 7020–7319 | 7745 | 85A |

Each sample covers 2,710 bytes including party, inventory, events, movement, combat and RNG. The comparer checks both old and new values of the saved return and cursor until they are replaced. The command stream moved from 42 to 53, so the expected pointer values differ. The camp schedule matches all other bytes over 40,180 samples, all 12 screenshots and all 22 grants. Julian reaches the supply sequence on frame 27100 and Khalid on 26077. The repeated-battle schedule matches all gameplay state over 40,300 samples. It has two tightly scoped visual and scratch differences on Julian’s route. Exactly three background pixels differ on scanline 6 of frame 10533. At frame 14206 only, the word at 7E:22F0 is 00FF instead of 2319. Both exceptions are asserted explicitly.

The earlier Elm trial at 8a2069ec reproduced a later Khalid divergence. The field RNG cursor first differed at 14549, after a play timer difference at 14401. A separate diagnostic showed the interrupt return moving within the FE:C16C wait loop. At 14322 the byte in 7E:000A already differed. C0:01AA samples the horizontal counter for this value. Restoring Elm’s entire WRAM at 14000 in a diagnostic replay still produced the divergence. Installing the hooks with the old event slots reproduced the old RAM snapshots. These observations point to instruction timing. None of the acceptance captures writes working RAM. Moving the hold earlier shifted the failure point. Extra pauses and a bank-wide slowdown were rejected because they changed other outcomes.

The current Elm build adjusts the matched player-name path in 4F 5C. Khalid has one match, Julian two. A balanced push and pull with eight NOPs on Khalid’s match leaves the registers and name bytes intact. The change does not read or patch the random number generator. It restores the measured results under both schedules. Other controller timings and physical hardware remain unverified.

## Recheck

From the project root, run `python3 -B -m unittest discover -s tests -p 'test_tavern_84c.py'`. The local evidence uses the supplied source data and the installed Snes9x and Mesen cores. Recheck the retained captures with this Python snippet.

```python
from tools import elm_build, juniper_tavern, rowan_build, tavern_84c as t
from tools import tavern_84c_forest as forest

source = juniper_tavern.expanded(rowan_build.build())
standalone = t.build(source)
t.verify(t.ROOT / "b66779c1", source, standalone)
t.verify_watch(t.ROOT / "watch", source, standalone)
elm = elm_build.combine(source)
t.verify(t.ROOT / "4b72b4b6", elm, t.build(elm), heroes=("julian", "monika"))
forest.verify(t.r.WORK / "elm-forest/elm", t.ROOT / "rng/8a2069ec", t.ROOT / "branch/0-28600")
forest.verify_camp(t.ROOT / "actual")
```

For fresh captures use empty folders with `t.capture(root, source, standalone)`, `t.watch(root, source, standalone)`, `forest.capture(root, elm)` or `forest.capture_camp(root, elm)`. The optional `heroes` argument on `t.capture` selects the two Elm controllers. The `forest.capture` directories are `elm`, `early` and `current`, respectively. Use `t.build(elm, forest=False)` to reproduce the failing timing case.

## Named Elm pager

[Pager comparison](../work/tavern-84c/0cbff2ef/index.html) · [Name replays](../work/tavern-84c/0cbff2ef/arrival/results.json) · [War camp replays](../work/tavern-84c/0cbff2ef/camp/results.json)

The independent pager trial accepts only the named Elm image at `05774d11bb358ae16cfaf9e4e4ba8cb6a37f5ffd506234bcc150b148dc418208`. It produces `0cbff2ef2e083212819d7222866ee5f413839d041ed97fae386e6141802a4652`. The tests reject the pre-pager control, intermediate layout and patched output as inputs. They compare every change against the 4b72b4b6 trial and check both checksum pairs separately.

The named pager and its trial repeated Julian and Monika’s ten paired replays with the English deletion behavior enabled. All 610 checked pages matched. The two trial images produced identical screen captures and traces on those routes. Both late camp holds reached the same grant frames, inventory states and endings as before. The earlier 4b72b4b6 camp and the pager trial had identical state recordings and screenshots under that schedule.

```python
from tools import tavern_84c as t, tavern_84c_forest as forest

pager = (t.r.WORK / "elm-tests/trial.sfc").read_bytes()
trial = t.build_pager(pager)
root = t.ROOT / "0cbff2ef"
t.verify(root / "arrival", pager, trial, heroes=("julian", "monika"))
forest.verify_camp(root / "camp", parent=t.PAGER)
```
