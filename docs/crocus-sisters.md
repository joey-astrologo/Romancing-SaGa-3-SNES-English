# Sarah asks Ellen to come along

[Compare the two routes, choices and names](../work/crocus-sisters/paired/index.html)

The study uses Crocus with the empty Primula field reader, SHA-256 `82a3aa4a99f16e068cf618e7a82d44f353ab9d91dab9f3ba9fb7f322d7391b82`. The independent translation is `ef9e833cca40e79bf3b472dc25104840b3661ba599e0e98da036d8cbf0445a9d`. A separate verification of the same scenes on Heather and Aster passed all fourteen pairs.

## Getting to the table

The Snes9x tape chooses Sarah and enters **Luna** on the keyboard. The two cartridges agree through frame 214,723 on the entire walk, including the WRAM digest on every frame and 15 pictures. They reach the Loanne tavern on map 05A at 214,377. A checkpoint at 214,674, facing Julian, is the starting point for the eight controller continuations.

The older [Cumin walk](cumin-walk.md) diverged in the forest on the newer image. Replaying the same inputs from frame 63,000 on Crocus and this translation gave identical traces through 66,998. Relative to Cumin, the first clock change was at 63,830 and the first RNG change at 63,900. A later movement attempt ran into a battle. The new tape keeps the first 99,000 inputs, waits for the battles to end, revises the forest crossing and adjusts the turns in the snowy area. The full recording starts at power-on and uses no checkpoint or memory edits en route to the tavern.

| First visit | Sarah's travel flag | Ellen’s caller | Travel reply | Final party after declining | Final party after inviting Ellen |
|---|---|---|---|---|---|
| Tom, lower left | 11 CA 10 | 477 → 47B → 47C → 47D | 490 · Pidona | Sarah, Thomas | Sarah, Thomas, Ellen |
| Khalid, upper right | 11 C1 A0 | 477 → 47B → 47C → 47D | 492 · North | Sarah, Khalid | Sarah, Khalid, Ellen |

Sarah accepts the first companion's invitation and walks to Ellen. On the 150-frame schedule these paths reach 47C at 216,044 and 215,923 respectively. Both travel replies now have controller evidence for Sarah. The earlier [Cumin travel study](cumin-travel.md) used assisted setups for them. The new check never edits the NPC interaction number or travel flags.

## Eight Steam records

| Script | Lines | Placement, end exclusive | Marks |
|---|---|---|---:|
| 47C | 49674, 49686, 49688, 49695, 49705, 49719 | 4F:83C8–861C | 114 |
| 47E | 49745, 49750 | 4F:861D–86BF | 30 |

The Japanese records encode exactly at the original script positions. All eight English records retain their Steam wording and punctuation. The two choices use the native order. The first branches directly to 47E. The second stays in 47C, then uses B39, B3A and B3C to recruit Ellen. Native markers for 47D, 490 and 492 remain unchanged.

The first answer gives Ellen a third page in 49674. The invitation gives Sarah a third page in 49695. These turns take one or two additional presses, respectively, between the shared taps. At both 150- and 225-frame intervals, position, control, RNG, clock, funds and the party/flag hash agree on every frame. The original answer returns control 78 frames after the final press on the refusal path and 23 frames after it on the recruitment path. Both timings match the translation. The older 492 answer scrolls its first row away as the new speech begins. This is the existing window behavior.

The name in 49705 starts on its own row. The 4F:85A1 branch uses Sarah’s native slot 02 and the Primula live template. The default spelling and the typed spelling have identical pixels. On six extra continuations, the test changes only the stored name to the original Japanese bytes, I, Li, WW, typed Sarah or eight Ws. The question mark follows the final letter even in the widest case, ending at x109. The only depth change is the original 7E:D56D name call, whose two to nine frames are replaced by the inline text at depth zero.

The checker covers 257,114 frames per cartridge, 128 full dialogue panels, every highlighted choice, 12 explicit script waits and all 144 marked blocks. The other interactions, including 47B's Japanese line about returning to Sinon, remain for later work.

## 47B follow-up

Steam 49652 maps to FB:29EF–29FC. Its live place token 3B 0A is at FB:29F3. The same source appears in [Cumin's sisters script](cumin-sisters.md) for 48A, using slot 0A and raw Sinon bytes 8D 9A AE at FD:1E24. A later reader should verify bank, cursor, script limit, name bytes and length. Keep the two native jumps on 34=A and 33=A to 47C. Steam 49664 is the ordinary fallback with an implicit wait at the event boundary. A complete follow-up should also test visiting Ellen with no companion, then Tom-first and Khalid-first again.

## Reproduction

Run `python3 -B -m unittest tests.test_crocus_sisters`. The retained study uses the local Steam database, game files and Snes9x recordings. To record a fresh pair use an unused folder.

```python
from tools import crocus_sisters_check as c

root = c.g.ROOT / 'fresh'
base = c.g.parent()
image = c.g.build(base)
c.u.paired(root, base, image)
print(c.verify(root, control=base, image=image))
(root/'index.html').write_text(c.gallery(root))
```
