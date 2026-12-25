# Khalid’s farewell at Loanne Palace

[Controller comparison, other branches and edited names](../work/throne-farewell/evidence/index.html) · [Measurements](../work/throne-farewell/evidence/results.json) · [The preceding audience](throne-katarina.md)

The same question and answer play in three events. On Khalid’s route they lead out of the palace. The other two callers continue with a question about Katarina’s hair. This private trial changes only the shared dialogue and its readers.

| Event | Native range, end exclusive | Steam | English |
|---|---|---|---|
| B6A | FC:D6DD–D6E7 | 72881 | What are your plans? |
| B69 | FC:D683–D6DD | 72851 | Nothing really, though I'd given some thought to going to Lance to see the Matriarch's tomb. |
| | | | Take care of your sister. |
| | | | Lady Monika, s'been a pleasure. |

Each Japanese message has a unique byte match in the SFC event banks. The source check includes the original place and character commands and supplies the glyph code for 墓 locally. The builder checks Steam’s exact words, punctuation and pauses. The final salutation occupies two lines so the punctuation stays attached to the live name through the widest keyboard edit.

## Khalid’s route from power-on

Two Snes9x runs use identical buttons. The first 6,684 boss samples match, as do the earlier field states through frame 74,800. The verifier compares event, position, activity, map, RNG cursor, party digest and player name on all 24,851 field samples. Script cursors, name buffers, window pixels and full WRAM hashes can differ after the dialogue begins.

| Wait | Japanese starts | English starts | Both advance |
|---|---:|---:|---:|
| Plans | 74,810 | 74,810 | 75,100 |
| Lance | 75,154 | 75,142 | 75,300 |
| Sister | 75,318 | 75,311 | 75,500 |
| Monika | 75,516 | 75,520 | 75,700 |

The two native skips before the first pause preserve its start frame. The remaining waits become available 12 frames earlier, seven earlier and four later. The recorded taps advance both versions. The test does not cover a tap before a new wait becomes available. Both versions resume B5F at FC:D305 on frame 75,760, reach map 04B at 75,788 and match on the following 720 script samples through frame 76,479. The two exterior screenshots match byte for byte.

## Other callers and edited names

Three **assisted pairs** start from each image’s own B59 checkpoint. The harness changes the two route flag bytes at 55:5847 on frame 74,655. They are restored on the first frame of the selected event. B60 also has a nested test with a saved event 412 return to FB:0E28. It exercises the third level of the live name stack. These tests use the game’s scene branches on the palace map and do not establish a complete playthrough from the other protagonists’ openings.

| Branch | First B6A tick | First B69 tick | Return tick | Return PC | First B66 tick |
|---|---:|---:|---:|---|---:|
| B60, both depths | 74,803 | 75,506 | 76,158 | FC:D344 | 76,339 |
| B61 | 74,805 | 75,306 | 76,160 | FC:D4B9 | 76,340 |

The B60 routes receive the original additional press on the transition between speakers at frame 75,500. Both versions then accept the same three answer taps. B60 closes the first speaker’s window as the answer opens. B61 retains it. Each matched pair reaches the same Japanese B66 screen. The next Steam records are 72818, 72822 and the pause at 72826. They address Katarina by live name and ask about her hair. That exchange remains untranslated in this trial. Khalid’s B5F route returns to the street without visiting B66.

Eighteen **assisted name checks** use I, W, Jo, WW, Luna and eight W’s. One set changes the player and name at the audience checkpoint. The other two change those fields only during the B69 answer, on B61 and on nested B60. All three groups check the exact name bytes, punctuation, repeated lookup for one or two letters, return and every visible foreground pixel. The five-pixel gaps before Lance and Monika are measured from the screenshots. The B61 and nested B60 edits restore the original player details at the end of the answer and verify the next screenshot again.

## Where the dialogue goes next

Reading the unmodified B60 and B61 callers after the captured B66 stop points to the following shared sequence. These are candidate links for the next translation pass. Only the opening B66 screen has playback evidence here.

| Order | Event | Steam | Content to check |
|---|---|---|---|
| 1 | B66 | 72818, 72822, 72826 | Katarina’s name, hair question and pause |
| 2 | B62 | 72747 | “Milady...” and a timed movement |
| 3 | B63 | 72760 | Confession and the sword, item 10 |
| 4 | B6B | 72888 | Terms of exile, item 10 and place 08 |
| 5 | B67 | 72831 | Monika’s objection, with Mikhail named in Steam |
| 6 | B64 | 72788 | Katarina’s promise to return with the sword |
| 7 | B6C | 72914 | Question about the theft |
| 8 | B65 | 72805, 72807, 72809 | Two timed fragments and a reply |
| 9 | B6D | 72935 | Dismissal |

## Integration

Input SHA-256 `5be3e0e50b1b844f07fc06f3b20fc9eac487ef427f07acc4b0e8113ea1fd41ce`. Trial SHA-256 `94ce1d30efba795f038381a3bac2ba57e494bfb18c5e7e7a9d812a147807c034`.

The two event copies use 55:5C00–5D18 inclusive, below the 55:6000 reader. B6A ends at 55:5C28, where B69 begins. The selected name code and masks occupy parts of 55:7700–7BCF. The new keyboard guard uses the existing 55:0009 branch and 55:0075–007D. The local keyboard loop supplies the “Lady” prefix and comma. A third-depth fallback uses the four blank bytes at FA:5B08 and the displacement at FA:5B3B. The ordinary nested path uses the rejected-name jump at 53:6070. Both check the event, saved bank, limit, return PC and the live bytes before drawing a default name.

Two earlier dispatch layouts intercepted nested names before the Caldawing test. Neither completed the established controller capture sequence. The final guard runs after that test. It preserves the successful bank 53 handler and the earlier forest, army and palace comparisons. Mesen verified all 3,072 directory rows and 229,379 marker cases, including 1,662 bank 53 and 318 bank 55 markers. The 53 new bits lie in 54:1B80–1BA1.

```sh
python3 -B -m unittest discover -s tests -p 'test_throne*.py'
python3 -B - <<'PY'
from tools import throne_farewell as f
base = f.SOURCE.read_bytes()
image = f.build(base)
assert f.r.sha(image) == f.SHA
print(f.verify(f.ROOT / "evidence", base, image)["routing"])
PY
```

A fresh run uses `f.record(root, base, image)` then `f.write(root, base, image)`. For another explicitly pinned combined image pass `candidate=sha` to `record`, `verify_pair`, `verify_branches` and `verify_edits`. The selector and marker check uses `verify_probes(root, base, image)`.
