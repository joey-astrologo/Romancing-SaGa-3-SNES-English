# Monika thanks Khalid and Thomas

[Before and after](../work/throne-follow/evidence/index.html) · [Measurements](../work/throne-follow/evidence/results.json) · [Preceding address](throne-return.md)

The next four Steam records in B59 are translated verbatim. The fifth record, Thomas’s reply, was already present. The repeated Japanese thank-you has multiple matches. The two speaker IDs, the replies, window commands and intervening timers identify a unique 99-byte sequence at FC:CB18. The mapping for 謝 comes from the original 感謝 in that sequence. Both languages and the prior script have digest guards.

| Steam | English |
|---|---|
| 71589 | Sir Khalid, |
| 71593 | your prowess with a blade saw us through. Thank you. |
| 71598 | I'm just a sword for hire. Save your thanks for someone else. |
| 71612 | Sir Thomas, thank you for helping us. |
| 71620 | Your kindness humbles me, Milady. |

The first upper box uses the game’s wide preset. Monika’s two body rows measure 138 and 145 pixels. The narrower 144-pixel preset scrolled the title away in the initial test. The script restores that preset before Khalid answers. His three rows measure 136, 112 and 73 pixels. Thomas’s two windows keep their original geometry.

Both titles use a live `4A` lookup. The first 16-pixel block contains “Sir” and the next starts the name at a three-pixel offset. The actual ink gap is five pixels. The comma follows the name. The previous five names, flush-left Sarah and single-letter punctuation code remain active. The new prefix adjustment runs after the existing depth, bank, B59 event, script limit and return checks.

## Evidence

Two Snes9x controller runs from power-on followed the same Khalid route. The boss recordings agree on all 6,684 frames. Event, map, position, activity, player name, party digest and random cursor agree at all 23,451 field samples. The earlier address has matching pictures and waits.

| Milestone | Parent | English |
|---|---:|---:|
| Khalid name lookup | 72,664 | 72,666 |
| Khalid reply fully visible, timer starts | 72,710 | 72,721 |
| Thomas name lookup | 72,868 | 72,880 |
| Thomas reply starts | 72,888 | 72,899 |
| Thomas reply timer starts | 72,903 | 72,914 |
| Next manual pause | 73,804 | 73,815 |
| A advances the scene | 74,000 | 74,000 |
| B37 | 74,459 | 74,459 |
| B5F | 74,656 | 74,656 |
| B6A | 74,801 | 74,801 |

The automatic exchanges have no new button presses. Their original 116- and 132-frame holds remain in place, so the longer English responses still pass quickly. The script from Thomas’s reply onward is byte-identical after relocation. Its 12 existing markers and the `4E 01` skip over `50` are checked in the trace. Control flow agrees with an 11-frame offset from that reply to the next pause. At 73,970 only the eight-by-five-pixel blinking arrow region differs. Both runs advance on the same tap, display identical reward and next-prompt images and match on 1,265 consecutive post-alignment samples after normalizing the relocated cursor and limit. Full WRAM equality is not claimed for the translated scene.

Thirteen assisted recordings reload the start of B59 and set a player slot and keyboard name. These include W and eight W’s for both new titles. Every white pixel in the upper and lower windows, including punctuation, agrees with the Bold model in all 13 cases and the controller run. The seven preceding address pictures are also checked. These are local renderer tests, with no claim that all five protagonists took this route. Other entry paths, legacy edited kana and hardware are untested. The next untranslated exchange starts at Steam 71632.

## Reproduction and integration

Parent SHA-256 `06fd38e0502eebc37897e9b2ab00a67f9db82c8ad0052c68058f2e5733f11b64` is the standalone B59 opening. The standalone continuation is `c810f877453b3b3cb7614b28fab3f72cc6c42f7ff8dc1fda4b3d4bc40f03368b`. Use the following from the project root.

```sh
python3 -B -m unittest discover -s tests -p 'test_throne*.py'
python3 -B - <<'PY'
from tools import throne_follow as f
base = f.SOURCE.read_bytes()
image = f.build(base)
assert f.r.sha(image) == f.SHA
print(f.verify(f.ROOT / "evidence", base, image)["routing"])
PY
```

To record again, use `f.record(root, base, image)` in a fresh directory and then `f.write(root, base, image)`. The private cartridge and gallery are in `work/throne-follow/evidence`.

For integration, overlay `f.AREAS` after the prior B59 overlay with the existing guarded helper and refresh the checksum. The new end of B59 is 55:5978 exclusive. The bitmap changes at 54:1A72–1A9A. The extension adjusts the existing 55:6080 lookup and 55:619F prefix path, appends two name records at 55:6248, and uses 55:6800–6A16 for masks and the title offset. No other directory slot changes. Run `f.t.probes(root, combined)` followed by `f.verify_probes(root, combined_parent, combined)` in a fresh directory. The standalone probes checked 3,072 directory lookups and 229,379 routing cases, including 1,662 existing bank 53 markers and 128 bank 55 markers. Of the latter, 65 precede the two exchanges, 51 are newly added and 12 belong to Thomas’s reply. The probe expects this same bank 53 inventory.
