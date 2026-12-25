# Castle Leonid guest rooms

[Controller and companion screenshots](../work/thyme/aligned/castle/index.html) · [Isolated story pair](../work/thyme-castle/paired/index.html)

Thomas can reach the guest wing from Leonid's first audience. Take the right stairs and turn back down the center of the upper hall. This study translates both greetings in events `4DA` and `4DB`. The existing bedroom scene `4DD` still mixes English and Japanese. This change leaves its text intact.

## Matching Steam to the cartridge

| Scene | Steam | First wait | Second wait |
|---|---|---|---|
| Thomas route, 4DA | 45770 | These must be my quarters. | Good night, everyone. |
| Julian or Thomas answers Monika, 4DB | 45855, male | It looks like we'll be in this room. | Sleep well, Lady Monika. |
| Sarah or Ellen answers Monika, 4DB | 45855, female | I guess we'll be staying here. | Goodnight, Lady Monika. |

The Japanese bytes for 45770 match the cartridge directly. For the companion greetings the cartridge gets its first word from `4DC`. The separate Japanese records 45893 and 45839 match those pronouns and the rest of the greeting up through 様. Steam closes the Japanese variants with 。 where the cartridge breaks the line. The English standalone records omit the final period. The paired Steam record 45855 includes the periods and preserves both wordings, so it supplies both replies. The companion still addresses live actor 06.

The original opening of `4DA` selects the companion version when flag 36 is C. The opening of `4DB` sets B0 from the second party member. The translated script applies the original `33 B0 12` test to the entire reply in place of the pronoun call. During the reply the Japanese event register reads `4DC` and the English register stays at `4DB`. The original `4DC` remains available to other callers. The four observed companions cover IDs 0 through 3.

## Controller route

Both recordings start Snes9x with fresh FF SRAM and use the kitchen Thomas tape with player name Luna through tick 75175. They then diverge from the earlier cave walk. The guest input tape holds up 48, right 180, up 150, right 250, up 200, left 90 and down 200 ticks. It taps A for three ticks every 30 for 2,040 ticks. The return walk and final twelve taps are in `tools.thyme_castle.route()`. There are no memory edits on this pair.

| Tick | Matched outcome |
|---|---|
| 75176 | Identical full work RAM on entry to the guest walk |
| 75447 | Enter map 225 from 220 |
| 76198 | Start 4DA |
| 76476 and 76506 | Leave both waits on the same taps |
| 76521 | Start 4DD |
| 76673 and 78115 | Enter bedroom 221, return to 225 |
| 79157 | Return to the hall on 220 |
| 79520 and 79527 | Start 4DF and Leonid's 4E1 cave directions |
| 79979 | Dialogue finished, Thomas at 248,288 |

Both scripts keep two waits. The first becomes ready at 76458 in Japanese and 76453 in English. The second becomes ready at 76496 and 76488 respectively. The earlier English availability leaves both recorded advances intact. The verifier checks every guest tick for matching controls, map, position, active flag, random state, play clock and party data including funds. It also checks exact English Bold pixels and the fourteen unchanged screenshots surrounding the two greeting frames. Relocated script and return addresses naturally differ.

## Assisted coverage

Each cartridge saves its own state at 75176. At 76369 the fixture temporarily sets role C, orders the same five actor IDs with Monika and the desired companion first, and provides Monika's name in the player slot. The game sets B0, selects the greeting and renders the name itself. The fixture restores the edited bytes at the start of 4DD. These cases demonstrate the branch and name reader. They do not establish a controller-only Monika approach.

| Companion | Name | Second wait ready in Japanese | Ready in English | Advance completed |
|---|---|---|---|---|
| Julian | Monika | 76498 | 76495 | 76506 |
| Sarah | Luna | 76499 | 76495 | 76506 |
| Ellen | W | 76496 | 76492 | 76506 |
| Thomas | WWWWWWWW | 76503 | 76500 | 76510 |

The eight-letter check initially advanced English a tap earlier. The shared 76504 tap was too early for Japanese, which waited until the next tap, shifting movement by 30 ticks. Both verified eight-letter recordings use 76508 for this tap. Both enter 4DD at 76524 and reach map 221 at 76676. The other three pairs enter 4DD at 76520 and reach 221 at 76672. All four return to 225 at 78115. The earlier availability remains possible for someone pressing during that short interval. The dialogue keeps native wait handling. The name and period occupy their own line in both versions of the translated greeting.

## Allocation and reproduction

- `53:3190–3263` holds 4DA and `53:66D0–67B6` holds 4DB, each with a trailing zero after its limit. Their bitmap entries add 53 marked blocks.
- `5D:7A60–7BDF` holds the name code, caller data and three masks for Monika with the period. The existing kitchen fallbacks at `5D:60B0` and `5D:60E1` chain into guards for return limit 67B7, event 4DB and cursor 6793. Other calls continue to their prior targets.
- The builder checks original bytes, mirror digests, directory slots, marker occupancy, candidate long references and the fallback instructions. The reference scan is a precaution and cannot exclude computed accesses.
- The isolated kitchen image `d369c955` gives `fb05dcb5`. The first combined test used `565d1b93` and `403d830c`. The [aligned battle reader](thyme-forest.md) was retested with `23134f3d` and `e0aae4a2`. All 72 guest screenshots and all ten route logs matched the first combined set. The image IDs are recorded alongside each capture.

Run the isolated tests with `python3 -B -m unittest tests.test_thyme_castle`. To compare fresh combined images use an empty output directory. To verify the existing set use `root=y.ALIGNED/'castle'` and skip the recording line.

```python
from tools import thyme as y, thyme_castle as c
base=(y.ALIGNED/'no_castle.sfc').read_bytes()
trial=y.read(y.ALIGNED)
root=c.ROOT/'combined-repeat'
c.record(root,base,trial)
print(c.verify(root,base,trial))
print(c.gallery(root))
```

For an isolated run use `base,trial=c.images()`. The existing isolated captures are under `c.ROOT/'paired'`.
