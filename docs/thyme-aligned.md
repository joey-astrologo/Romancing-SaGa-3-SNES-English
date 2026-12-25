# Thyme action timing

[Five party actions](../work/thyme/aligned/combat/index.html) · [Action checks](../work/thyme/aligned/combat/results.json) · [Julian lighting](../work/thyme/aligned/combat/lighting/index.html) · [Revised code](../tools/thyme_aligned.py)

The five titles from the [first trial](thyme-actions.md) retain their approved lettering, timing and widths. The revised cartridge is `e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610`. The control `0e05112815a7ca8fb595c1e20b7703997eff279f9aeaeecd75b0ee0bedb6c9db` retains the same kitchen, castle, menu, name and earlier battle changes. The first trial remains available for the [Julian field-clear comparison](thyme-julian.md).

## Low source addresses

The original Thyme dispatcher checked extra actor conditions when individual items fell through the Knee Split comparison. The result still fell back to the native Japanese renderer, but the extra cycles could move later object timing. The new CPX instruction at FA:5E64 compares X to 2861. The existing BCC still branches to FA:5E16. Knee Split and every lower address therefore run the earlier comparison and return, with the original PLP and JML at FA:5E1B. This includes FD:0288 and FD:02B0. Shadow Weave and the 2CDE action retain their existing handlers.

The four newly handled addresses below 2CD4 now enter the shared dispatcher through 5E:62D0 with P already saved. Shortening the per-title delay by 56 master clocks on those paths restored the measured CPU phase. Id Break already used the shared dispatcher. There is no new storage allocation.

## Evidence

- Both controller tapes reproduce all 170 changed pictures exactly. The before/after frame hashes, action records and palace combat records are identical to those of the previous trial. The only differences in sampled WRAM against that trial are a temporary graphics pointer at 09FA and a stack byte at 1F59. The verifier pins the exact changes separately and checks every frame against the unchanged control.
- Mesen reproduces the five action measurements and Knee Split. The assisted wrong-actor case retains the Japanese graphic and takes 552 extra master clocks before alignment, 876 after. The draw stays on the same frame and scanline with identical combat records.
- Julian’s ordinary route again matches all 25,300 Basil state records byte for byte, including the four-byte clear at frame 25,364. All 25,301 sample rows agree on action, actor, origin, width, RNG and status. The independent video replay shows three isolated changes in the moving forest light on row 5, at frames 22,175, 22,235 and 22,355. These affect 42, 42 and 21 pixels. The frames immediately before and after each match. No letter, character or panel changes. Japanese Brusque Slice in slot 153D and Headsplitter in 155B remain outside the five confirmed cases.
- The [forest tests](../tools/thyme_forest.py) exercise the optional item routes separately. All eight paired item runs reproduce the Basil result.

The no-action control is byte-identical to the control from the original trial, so its captures are reused. All trial captures and both Julian lighting runs are fresh. The five-action overlay on Basil alone has SHA-256 `1597e2c5f395f975323920ad2b2512aee015da4e1d5dedc31def5f9b0ea76262`.

## Recheck

```python
from tools import thyme as t, thyme_aligned as v, thyme_julian as j
root = t.ALIGNED / "combat"
control = (t.ALIGNED / "no_battle.sfc").read_bytes()
trial = t.read(t.ALIGNED)
print(v.verify(root, control, trial))
print(j.compare(t.b.FINAL / "routes/julian", t.ALIGNED / "routes/julian", "states.z"))
```

To create fresh evidence, call `v.replay(folder, control, trial)` and `v.lighting(folder / "lighting")` in a new directory. Then run `v.verify(folder, control, trial, write=True)` and `v.light_gallery(folder / "lighting")`. The focused checks use `python3 -B -m unittest discover -s tests -p test_thyme_aligned.py`.
