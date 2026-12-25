# Katarina’s confession

[Japanese and English screens](../work/throne-confession/evidence/index.html) · [Checks](../work/throne-confession/evidence/results.json) · [Previous exchange](throne-hair.md)

Event B63 is shared by the B60 and B61 palace branches. Steam 72760 matches the Japanese script at FC:D59D–D5FC. The two English pages preserve the Steam wording, punctuation and both pauses.

> Milord... I have a confession.  
> The Masquerade has been taken  
> from my possession.

> I know this gross failure is  
> punishable by death, but I ask  
> you to grant me the opportunity  
> to retrieve the sword.

The Japanese text names Mikhail and mentions the sword twice. Steam uses “Milord...” and later “the sword”. The one explicit Masquerade reference still uses the original item command. Its operand 10 hex refers to a variable. The preceding B62 command sets this variable to 34 hex, the Masquerade’s slot. The name has a five-pixel gap on both sides. The English reader checks all six name bytes and draws the adjoining parts of “The” and “has been” from the same masks as the name.

## Emulator evidence

Both recordings on Khalid’s uninterrupted route reach the street without entering B63. The verifier matches all 24,851 field states including WRAM hashes, 6,684 boss samples and 54 captures.

The confession evidence comes from **assisted** replays of B60, B61 and a nested B60. These reuse the [farewell branch flags](throne-farewell.md), restoring them at entry to each caller. They use the same post-boss checkpoint, which matches byte for byte between the parent and trial. The nested case brings the Masquerade reference to stack depth three. The other two use depth two. The tests track the actual live item buffer, the cursor of each byte and the return to the script.

| Event | B60, both depths | B61 |
|---|---:|---:|
| First B63 command | 76,926 | 76,924 |
| Japanese first pause starts | 76,968 | 76,966 |
| English first pause starts | 76,958 | 76,956 |
| Advance first page | 77,200 | 77,200 |
| Japanese second pause starts | 77,266 | 77,266 |
| English second pause starts | 77,249 | 77,249 |
| Advance second page | 77,500 | 77,500 |
| Enter B6B | 77,606 | 77,507 |

The English pauses become available 10 and 17 frames earlier. Each pair advances on identical taps. B60 waits for another input at FC:D37F after the confession. The recorded tap starts at 77,600. B61 goes directly to Mikhail’s reply while retaining the confession in the lower window. Each comparison checks every foreground pixel on the two English pages and the next Japanese question. Event, map, location, activity, party, player name and RNG cursor agree on all 5,838 samples in each pair. Full WRAM hashes can differ once the confession starts. The next dialogue is B6B, Steam 72888, still Japanese in this trial.

## Reproduction

Parent SHA-256 `fdad63a0ad56476077d103c2a98fea77d4c8b9bc7fac421d15d4c143e734a5fa`. Trial SHA-256 `492416d2b979ee737c5b8f0fe9a146be06d33d1f33af6270f48a50a235285d7b`.

The 296-byte script occupies 55:5D90–5EB7. The nested reader is at 55:5F40–5FCE. A short branch at 55:7C05 reaches the local jump at 55:7BF0 only after the previous name checks miss. Two Masquerade masks use 55:7680–76FF and four use 55:7F00–7FFF. The 60 new markers occupy bits in 54:1BB2–1BD6. Mesen verified the 3,072 directory entries and 229,379 marker cases, including 391 active bank 55 markers and 1,662 in bank 53.

```sh
python3 -B -m unittest discover -s tests -p 'test_throne*.py'
python3 -B - <<'PY'
from tools import throne_confession as c
base = c.SOURCE.read_bytes()
image = c.build(base)
print(c.verify(c.ROOT / "evidence", base, image)["routing"])
PY
```

Use `c.record(root, base, image)` and `c.write(root, base, image)` in a new directory to recapture the evidence. For explicitly pinned combined images, pass `candidate=sha` to `record`, `verify_pair` and `verify_branches`. Use `verify_probes(root, base, image)` for the marker and directory sweeps.
