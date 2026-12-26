# Voices in the dark, both branches

[Paired screens](../work/larkspur-dark/e674caca/index.html) · [Reader controls](larkspur-pool.md) · [Approach](larkspur-rescue.md) · [Returning to Loanne](larkspur-return.md)

The private cartridge is `e674cacaf82056e24d378a6eedcd9b269d4969286802dfe39c4656e7448d7b48`. The control is Daisy with the empty 73 reader, `378c1769021f0b72e5cfe387c1d5d01f612bf06c59c2aa6d07e19d0400f901d1`. The study replaces two partially translated selectors from the [early pilot](batch.md#voices-in-the-dark), keeping the earlier bodies and marker tables intact. It also adds two name helpers.

| Event | Steam source | Additional rows | New body, exclusive end |
| --- | --- | ---: | --- |
| 4AB | 47516–47758 | 22 | 73:4068–4896 |
| 4AC | 47784–47961 | 17 | 73:7F48–8875 |
| 4B0 | 48121, 48123 | 2 | 73:0960–097C |
| 4B1 | 48128, 48131 | 2 | 73:097D–0B2A |

These are 43 provisional additions. The earlier 47547, 47564, 47883, 47909 and 47961 count once overall. Layout-only rows 47706 and 47724 add no words. The first two native exclamations at 47729 share a single Steam reaction. Each SFC speaker displays that same reaction. Scene commands, sound, party comparison, wake-up transition and destinations remain in their original order.

## Source and name handling

The compiler checks the complete Japanese event bytes, the earlier translated selectors and data, and the local Steam wording. Several Japanese newline tokens correspond to automatic wrapping or to text continuing on the same line in the SFC. See `source` in [the script builder](../tools/larkspur_dark.py) for the individual byte differences. Ordinary name substitutions choose the live spelling when the speaker refers to the current hero. Other references use the fixed English spelling. The original flag test 33 36 CC still chooses the hesitant version with a live Monika.

Steam 48128 calls its first part a number. The SFC command is 4F 2A 00 F3, which reads one **glyph** from the player name at 7E:F300. It handles a double-byte Japanese character and suppresses 00 and 50. In 4B1 the new script uses the existing 41 and 45 commands to select the initial from 7E:F300, temporarily changing EF00–01 from 19 F3 to 00 F3 and restoring it before the hesitation delay. The stock leading byte A4 selects M. English first bytes E6–FF select A–Z. The second line uses the full live name with the Steam period. The other protagonist hears “Uh...” followed by “Monika.” The episode does not write the name or change its save format.

The name probe starts just before the helper. It checks all 26 initial letters with lowercase continuations, plus five separate native fallback samples. Those samples include padding, zero, an uncapitalized first byte, a double-byte glyph and Julian’s Japanese spelling. They retain the stock indirect glyph and full-name commands. All 31 return to the manual wait with EF00 restored and the same party and story bytes after accounting for the exact elapsed timer ticks. The English keyboard capitalizes the first letter during acceptance. Unsupported imported names that share a recognized first byte are indistinguishable to the initial test. No claim is made about all malformed or arbitrary Japanese names. Companion aliases use character IDs elsewhere. They are not selectable Monika leads here.

## Controls and timing

These are **assisted** Snes9x runs. They start at the recorded deep cave checkpoint at 145,433. The fixture uses the established flame and role setup for Godwin, then lets the game enter 4AB from 4A5 or 4A6. The extra-speaker paths temporarily set F319 to 3 at the party check and restore it on the next sample. Name variants use the actual player-name byte format. Neither extra speaker nor renamed controls are claimed as fresh complete games. The ordinary two- and three-member controller exits from the other cave path are documented separately in [Returning to Loanne](larkspur-return.md).

Twenty pairs cover both leads, both branches and stock, typed default, Luna, I and eight Ws. All 510 English cave panels match the exact expected Bold pixels, including simultaneous speakers, interjections, timed rescues and first-letter substitutions. The original and typed default names look identical. Mesen verifies all 3,072 selector results, 147,912 CPU probes and all 804 new markers. Snes9x executes every mark across the main and initial tests. The full earlier 75 marker pattern retains all 6,002 hits.

| Lead and route | English audience begins | Field control returns | Room |
| --- | ---: | ---: | --- |
| Julian, 4AD | 151,838 | 152,888 | 051 |
| Monika, 4AD | 152,738 | 153,789 | 056 |
| Julian, 4AE | 152,754 | 154,289 | 051 |
| Monika, 4AE | 153,654 | 155,190 | 056 |

The Steam version adds a manual advance at 47635 and 47692. The wider panel following “But...” already waits for a button at the overlapping-window command. Adding another explicit 2C there would make the player press twice. On 4AC, 47784 uses one fewer advance and 47866 uses one more. Each press lasts three ticks. The earlier and new tapes otherwise agree in the ordinary comparison.

The Japanese reader prints one cell per original name character. The final two calls for Monika and the final call for Julian occur **after** the last 4AB advance. The English renderer reserves enough cells for the longest possible name. That difference shifts the earlier build’s audience arrival by the following ticks relative to the English one.

| Lead | Stock | Typed spelling | Luna | I | Eight Ws |
| --- | ---: | ---: | ---: | ---: | ---: |
| Julian | 0 | +2 | 0 | −3 | +4 |
| Monika | 0 | +6 | +2 | −4 | +10 |

All 4AC offsets are zero. Without alignment, every lead regains control at the same tick and the final pictures match. On the Julian 4AD typed, I and eight-W runs only, play time ends at 00:38:45 plus 11 ticks on the earlier image and 10 ticks in English. At return this is the only differing byte in EF00–FAFF. All other final clocks agree. The check preserves the 26 affected palace pictures, pinning the positions and both RGB values of the 2,522 changed pixels. They belong to the two torches and two blinks of the advance arrow at 153,088. No other pixel differences are allowed in those pictures.

The seven additional alignment captures move only the earlier control’s A press at 47713 by the opposite of the offset above. This matches the time spent drawing each name. The comparison then has identical event IDs, rooms, positions, field activity, RNG, clock, money and party hashes across **175,660 samples**. Every audience picture and exit picture matches exactly, as do the command cursors and depths from the audience entry onward. The raw unaligned control traces are retained separately and pinned. No timing adjustment was made to the counter, movement, randomness or battle code.

## Spacing notes for polish

Keep the speaker positions and the original dark background. The longest nine-cell line advances 134 of 144 pixels, with the widest live Julian. The longest wide line advances 180 of 224 pixels. The earlier layout for 47678 automatically scrolled when Monika’s live spelling reached cell nine of the last row. The corrected first line now advances 133 pixels, breaks automatically, and leaves the last row at 116 pixels with eight Ws. The hesitation and completed name occupy separate rows in 4B0 and 4B1 so the native timed gap stays visible without inserting a large horizontal space.

## Repeat

Run `python3 -B -m unittest discover -s tests -p test_larkspur_dark.py`. Reproduction needs the earlier cave state. Use a fresh directory.

```python
from tools import larkspur_dark_check as c,larkspur_dark_initial as initials,larkspur_pool_run as pool
s=c.s
folder=s.ROOT/'repeat'
base=s.parent()
trial=s.build(base)
c.u.record(folder/'trial',trial)
c.u.record(folder/'control',base,False)
c.u.align(folder)
pool.probe(folder/'routing',trial)
initials.record(folder,trial)
print(c.verify(folder))
with (folder/'index.html').open('x') as out:
    out.write(c.gallery(folder))
```

For a cumulative cartridge the strict callable is `c.u.record(folder,cart)` followed by `c.joined(folder,cart,digest)`. It expects every trace column, including whole-WRAM hashes, to match. Any unrelated renderer state changes require separate analysis.
