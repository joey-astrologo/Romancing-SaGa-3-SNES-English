# Palace staff in Loanne

[Paired Snes9x screens](../work/orchid/staff/paired/index.html) · [Measurements](../work/orchid/staff/paired/results.json) · [Scripts](../tools/orchid_staff.py) · [Earlier kitchen visits](cress.md)

This independent trial adds **12 provisional Steam records in eight scripts** on Anemone. It leaves reader code alone. All eight Japanese scripts are reconstructed from the local source with native opcodes and checked before installation. The Japanese Steam record for 446 adds a line break after the first sentence. The comparison removes that break. The English keeps the words, punctuation and pauses in the supplied Steam localization.

| Events | Steam | How the speaker was reached |
|---|---|---|
| 444, 445 | 52270, 52274 | Direct and automatic guard greetings with temporary role flags |
| 446 | 52289 | Walk to the first attendant from a Julian palace checkpoint |
| 447 | 52313, 52324, 52326, 52328, 52332 | Walk to the second attendant, try each answer and B |
| 449, 44A | 52365, 52372 | Temporarily redirect the first attendant to 449, then test its default and alternate role |
| 44E, 450 | 52431, 52454 | Walk to the cook, then repeat with the alternate audience flag |

Six routes use only buttons from verified checkpoints. Eleven use temporary name bytes, role flags or an NPC script change in emulator memory. The test regenerates each intermediate checkpoint from Julian’s earlier frame 135,253. It does not establish an ordinary route to the 449 speaker. The direct guard variants set the party role at F484 or F485. A separate study is needed for 44F and its Monika name.

## Reading and appearance

The first attendant addresses the live party leader in 446. Ten-pixel menu digits are unrelated to this ordinary-resolution text. The existing proportional Bold renderer breaks the first speech before “the palace” to keep the name and period together. The last line measures 69 pixels with I, 89 with Luna, 96 with Julian and 136 with eight Ws. The stock and typed Julian pictures are identical. The other attendant's Japanese opening also uses 39 00. Steam 52313 omits the vocative, so the English starts with “I'm curious...” and has no fixed character name.

For final polish, check the 185-pixel question in its wide window and the 121-pixel middle answer in the narrow menu. The 131-pixel final reaction stays inside its 144-pixel field. Five ordinary spaces position the short salute at the Japanese inset. All three highlighted choices and their unselected neighbors match the font, and B leaves the selection alone.

## Controller evidence

Snes9x compares 13,095 field samples on each cartridge across 17 paired visits. Event IDs, position, movement state, random cursor, clock, funds and party agree. The Japanese name reads run briefly in WRAM. The English automatic greeting finishes a nested return one sample earlier at 135,806. Both automatic greetings return control at 135,964. The other direct greetings exit at 135,664, the cook at 136,441 and both assisted speeches at 137,885.

The English in 446 adds two manual advances on 137,876 and 138,026, each held for three frames. The same final press returns control at 138,182. The 6 × 7 fireplace animation at 138,334 matches a separately replayed Japanese control at 138,332. All other exit images match at identical times. All answers in 447 give the same response and return control at 138,110. Trying B first delays the confirming A and moves both exits to 138,270. The original and trial sets contain 43 and 57 captures respectively.

The trial digest is `6662288370438bfa2c357a4a825fbb32d9b6c9c7b675371b038fe70754fc2806`. Four Primula runs start at 4F:AD50, B088, B210 and B610. They take 372, 308, 157 and 189 bytes including terminators. Eight selectors and four bitmap slices supply 174 additional markers. The Mesen checks cover 3,072 selectors, 74,184 bank probes and 276 name branches with 534 total active markers. No release or staged image was written.

## Repeat the checks

Run the isolated recordings in a fresh directory using the existing local palace checkpoint.

```sh
python3 -B -m unittest tests.test_orchid_staff
python3 -B - <<'PY'
from tools import orchid_staff as staff, orchid_staff_run as run, orchid_staff_check as proof
run.approach(staff.ROOT/'fresh-entrances')
staff.replay(staff.ROOT/'repeat')
print(proof.gallery(staff.ROOT/'repeat'))
PY
```

For a combined image use `run.record(folder, cart)` followed by `proof.joined(folder, cart, digest)`. The joined check requires the same script edits, inputs, full field trace, core report and pictures as the standalone English captures.
