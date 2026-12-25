# Tatyana joins in Myules

[Paired gallery](../work/myules-third/paired/index.html) · [Timing and routing](../work/myules-third/paired/results.json)

This independent trial continues the Myules controller replay through the third encounter. Katarina stays at the foot of the steps after Tatyana catches her twice. The girl catches up once more, tells Katarina she has no friends and announces that she is coming along. In this run the game picks **Souffle**. The party grows from one to two.

## Source and branches

The trial matches 23 Steam records to 18 SFC events. The builder checks the Japanese bytes at each speech, then compares each English variant with the local Steam text after substituting the original names and normalizing line breaks. Four Japanese replies that serve two speakers each now select the corresponding English wording with the existing A9 speaker flag.

| Speaker | First answer | Second answer | Name question | Ending | Street returns |
| --- | --- | --- | --- | --- | --- |
| Julian | 8E0 · 18120 | 8E5 · 18186 | 8E9 · 18229 | Joins | 21,475 |
| Thomas | 8DD · 18086 | 8E3 · 18171 | 8E8 · 18223 | 8EC · 18239 | 21,605 |
| Mikhail | 8DE · 18093 | 8E4 · 18177 | — | 8D0 · 17935 | 20,757 |
| Khalid | 8E0 · 18120 | 8E3 · 18171 | 8E8 · 18223 | 8EC · 18239 | 21,605 |
| Sarah | 8DC · 18072 | 8E1 · 18144 | 8EB · 18235 | Joins | 21,475 |
| Ellen | 8DF · 18098 | 8E2 · 18164 | 8E8 · 18223 | 8CF · 17927 | 21,605 |
| Katarina | 8DF · 18098 | 8E1 · 18144 | 8E8 · 18223 | Joins | 21,625 |
| Monika | 8DC · 18072 | 8E6 · 18199 | 8EA · 18232 | Joins | 21,475 |

Tatyana’s shared lines are 17854, 17868, 17889, 17900 and 17911 in 8CF. Thomas and Khalid use all of Steam 18171 in one three-line window. The original SFC does not pause after “Wish I could help you,” so this version keeps the sentence together. Mikhail’s “That is indeed a grave matter.” leads to the original timed “Bleah!” rejection. One skipped byte after the lettering preserves the native timer and exit. The alternate encounters in 8D1, 8D2 and 8E7 are outside these recordings and unchanged. Full-party refusal is untested.

**Live substitutions.** The SFC uses slot FF for 友達. Each of the nine matching plural references keeps command 4A FF. Eight fall after another word, all with five blank columns between the letters. Monika’s first answer places “friends” at the start of the third row. Steam uses a literal singular “friend” in 18144 and 18199, and omits the first reference in 18186. Those places follow Steam. The second reference in 18186 stays live.

The 50 bytes around 4F 2F 00 in 8CF retain the SFC random draw, arithmetic, name lookup and recruitment sequence. The reader checks the saved script address, limit, buffer length and actual Japanese name bytes before drawing the corresponding Steam name and period. Slots 33–40 are Sherbert, Mille Feuille, Candy, Crepe, Souffle, Bavarois, Eclair and Tarte. These are the local Steam spellings. This trial concerns the dialogue display. It does not rewrite the character tables or the menus.

## Evidence

* One cold Snes9x pair runs 21,950 frames. The control and trial have identical full memory digests through frame 20,138. Both enter 8CF at 20,139. Three-frame A presses begin at 20,250 and repeat every 150 frames through 21,750. Both draw the alias from slot 37 and finish with party bytes 25 12 at 7E:F080 and count 2 at 7E:F319.
* Eight assisted pairs resume from each version’s own frame 20,134 checkpoint. They temporarily set the low nibble of 7E:F4BE to exercise every reply while leaving Katarina’s sprite and party intact. They restore the nibble at 21,900. Only Mikhail refuses to recruit. Both scripts hold his timed rejection from 20,714 through 20,749.
* Eight further assisted pairs change only the random input byte at 7E:EF10 immediately before multiplication by eight. The SFC assigns the alias, reads the name at 7E:D56D and puts that same slot number into the new member’s record. Each check compares the high product byte, slot, party count, identity and every visible text pixel.
* The paired traces compare map, coordinates, buttons, RNG, activity and the full F000–F4FF party and flag digest on every frame. Three speakers need two extra frames to scroll into the next reply. The event ID differs briefly at 20,553–20,557 for Thomas, Sarah and Monika. All scheduled presses advance and every exit matches its control. Exact wait starts differ between languages. The report records them for each branch. These runs do not establish the earliest possible single-frame press.
* The tests compare all foreground pixels across 162 translated dialogue screenshots, check identical street captures and observe all 329 new markers. The directory and bitmap probes verify 3,072 selectors and 229,379 dispatch samples in Mesen, with 2,352 markers in bank 53 and 391 in bank 55.

## Storage and replay

The scripts and trailing zeroes use 53:5CC0–5F97 and 53:1800–1C2F. Their marker segments are 54:0B98–0BF2 and 54:0300–0385. The name readers chain from the fallback jumps at 53:7027 and 53:6FBF. Code, descriptors and masks fit 5D:8000–8FFF. The scripts and masks replace verified copies of original lower-bank data in the expanded image. The original copies remain intact. The guard checks the parent digest, mirror contents, empty slots and marker bits, earlier jumps, and a scan for common long calls, jumps, loads, stores and comparisons. All matching patterns predate this trial and derive from the original bytes. A static scan cannot rule out indirect consumers on untested paths.

The standalone trial SHA-256 is `0c3cbca3f7efab17b29037782696e65991a47461e23c39ef11bc4dca9a2adad9`. The control is the original combined Myules `05a57bac`. Use a fresh output directory for a new paired run.

```sh
python3 -B - <<'PY'
from tools import myules_third as third
base = third.SOURCE.read_bytes()
root = third.ROOT / "repeat"
third.record(root, base, third.build(base))
print(third.write(root)["routing"])
PY
python3 -B -m unittest discover -s tests -p test_myules_third.py
```
