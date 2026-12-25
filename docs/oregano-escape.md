# Katarina’s rescue in Loanne

[Compare the Japanese and English dialogue](../work/oregano-escape/paired/index.html) or [open the same comparison with Rapid Volley installed](../work/parsley/prison/index.html). All pictures are Snes9x captures. The ordinary route starts at power-on, chooses to wait in Monika’s room and follows the guards into the cell. The key and name examples are assisted.

## Which lines changed

The [builder](../tools/oregano_escape.py) matches nine Japanese records from Steam’s `primes1` against event 412 and one from `primes0` against 413. Each match is unique within its original event. Records 62942 and 62949 start with an extra explicit line break in the Japanese Steam data. The matcher skips that one break in each. The English checks compare the full words, punctuation and individual pauses, allowing the line breaks to move.

| Steam | SFC file offset | In the game |
| --- | --- | --- |
| 62844 | 3B0CF5 | Katarina waits in her cell. |
| 62864 | 3B0D21 | The guard uses her live name. |
| 62874 | 3B0D39 | Katarina asks about Mikhail. |
| 62887 | 3B0D5A | The guard’s report uses the wide upper window. Steam mentions Godwin once and omits the original place name. The script retains one live Godwin in the possessive. |
| 62914 | 3B0DBC | Steam mentions Monika once. |
| 62928 | 3B0DD2 | The reply above Katarina gains a pause in English. |
| 62932 | 3B0DDA | Katarina’s question about Godwin and the chancellor covers two pauses. |
| 62942 | 3B0DF4 | The guard’s reply scrolls above the question. The text keeps Steam’s “slinked away.” |
| 62949 | 3B0E09 | Katarina proposes reporting to Mikhail. |
| 62972 | 3B0E30 | The alternate key branch uses Steam’s literal “Lord Mikhail” on the second page. |

On the ordinary route the English uses six live `4A` substitutions. The Japanese uses nine. The [reader](../asm/oregano_escape.asm) checks event, saved limit, return address, length and the first and last name bytes. For typed Katarina names the existing `4F 5C` command chooses the variable-width spelling and attaches the comma to the last letter. The other five substitutions still use the native reader.

## Replay evidence

The two sets of ten recordings each contain 174 pictures. In each set the verifier compares every white pixel on 74 English speech screens against the bold font, including previously drawn rows after scrolling. That checks 312 rows and 35 five-pixel word gaps immediately before names. The widest unedited line occupies 201 pixels in the wide report and 124 in a narrow window.

* With the ordinary controller schedule, 412 starts at tick 11,122. The 11 Japanese and 14 English dialogue captures lead to B59 at the same tick, 11,824. The English and Japanese events, positions and party including its timer agree for every recorded frame through 18,069. All 16 subsequent pictures through the gate match.
* A slower controller replay spaces the guard’s replies 120 ticks apart. It clears all 14 pauses and reaches B59 at 12,944 with the same party apart from elapsed time. This recording ends at 13,100.
* Three assisted replays temporarily substitute I, Li and eight W’s in the player slot from tick 11,122 through 11,499. Each greeting matches the expected lettering and punctuation. The default name is restored before the end of the cell scene. These tests bypass name entry.
* Two more assisted pairs change only the key flag at 11,122. A7 equal to 1 enters 413 at 11,123 and A7 equal to 2 enters it at 11,124. Both pairs keep both pauses and return control in the cell at 11,497. Every position and party sample matches its Japanese counterpart, as does the final picture at 11,600. These probes do not establish a controller route for obtaining or hiding the key.

## The walk through Myules to Pidona

The [long comparison](../tools/oregano_escape_town.py) uses Oregano as its control for both the isolated rescue and Parsley. The ordinary short replay alone did not predict the later town interaction. Reusing the entire earlier town tape missed Tatyana at 19,651. A separate search used checkpoints to find a working input. The final evidence starts at power-on with no memory changes or restored states.

The long English tape moves a single four-tick A press in B59 from 12,299 to 12,293. Both games show the same completed speech at 12,293. The adjustment changes the recorded input, leaving the game timers and NPC movement code alone. The two game cursors differ during the rescue and parts of B59, then agree from 13,726 except for the inactive return after event 496 at 18,859–18,868. That return retains the low word of the earlier prison script end, 0E28 or D396, while the active flag is zero.

* All 23,578 event, position, active flag and party samples agree from 11,122 to 34,699. The original `4F 27` at 11,821 restores the stored items at 11,822. Each of the four gear samples compares the player count, eight equipment slots, 64 bag bytes and all 256 storage counts. The inventory and storage changes match byte for byte.
* CPU registers and sound state agree at seven stops from 14,000 through 34,500. The encounter begins at 19,651. The wait picture and all 12 later pictures match. The full WRAM hashes become identical at 23,290 and stay identical through 34,699. Earlier residual differences include script addresses and display data. At first contact the nine remaining bytes are D502–D505 and D51D–D521. This establishes the tested Snes9x route only.

## Allocation and reproduction

The event slots point to 53:D000–D396 and 53:D397–D463 with exclusive ends. The original scripts stay intact. The bitmap at 67:A8E0–A9BF contains 202 markers. The builder checks for stray bits after the 40D end through CFFF and writes the entire new bitmap through D6FF, clearing all unused positions. The upper selector at 67:A206 uses the 413 end at 67:A50A on this image. The name guard uses the 412 end at A50C. The fallback at 67:CB48 leads to 67:E080, with the original fallback at 67:E0A8. The table begins at E100 and the masks occupy E820–EE5F. The script and marker writes stop before the separate 847 allocation.

The builder checks original bytes and mirrors, directory ownership, guard operands, and a scan for new long-address opcode sequences. The pre-existing matches are pinned at file offsets 07B678, 0BA718, 181C96, 18BF74 and their surviving mirrors. The 18BF74 sequence is already present in Oregano. The scan does not rule out every indirect reference.

The isolated study applies to Oregano `cbf3b20748964fcebd441393a4f4c78cf79e7bb91211603d0f25d7eb0f619ba7` and produces `22282c2508aab627b3519f1960995654eb1353d403852365aa9a394f78a5b64b`. The second prison comparison starts from the Rapid Volley control and produces Parsley `01f462ea17fc84c39e3494b8e5686399b43e451b3b19bb8514ad42e02ae97d14`.

Run `python3 -B -m unittest tests.test_oregano_escape` to recheck the isolated study. To repeat into a fresh folder, run the following from the project root.

```python
from tools import oregano_escape as e, oregano_escape_town as walk

base = e.o.read()
trial = e.apply(base)
root = e.ROOT / "repeat"
e.record(root, base, trial)
e.verify(root, base, trial)
e.gallery(root)
walk.record(root / "inn", base, trial)
walk.verify(root / "inn", base, trial)
```
