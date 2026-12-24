# Laurel · private 8 MiB test cartridge

[Gallery](../work/laurel/clean/index.html) · [Test ROM](../work/laurel-hardware/RS3-Laurel-ExHiROM.sfc) · [Recorded checks](../work/laurel/clean/results.json) · [Builder](../tools/laurel.py) · [Tests](../tests/test_laurel.py)

SHA-256 `5dc62de75e9554b9975492bca09220cdcf7c39e978961b1bc1568ee0ee70e1b6`

Laurel combines [Holly](holly.md) with the approved [camp lettering](../work/holly-monika/seven/index.html). Start with a separate save. The [standard Juniper ROM and IPS](preview-juniper.md) remain at 4 MiB during physical testing. The aligned Rowan test confirmed save persistence after power off on FXPak Pro. That result covers the tested Rowan file only.

## What changed

* Play through the camp with Sarah, then try Monika with a custom name. The default now has the same one-pixel letter gaps and left alignment as a typed Monika. All 64 measured joins have five pixels between words. The two lines replayed with the same name through both renderers match pixel for pixel.
* As Khalid, look for [Caldawing](yew-caldawing.md), continue through both army battles and follow the three-fight test route to Katarina in Loanne Palace. The earlier route used five fights. A later final dialogue press changes the approach. Matched presses on both versions reproduce the new route.
* The battle command tests cover 21 of 42 spell names in Thomas’s position. The ten [newer spells](larch-magic.md) have 30 assisted comparisons. The menu already lists all 42. Many later scenes, the business game and parts of the interface still contain Japanese.

## Regression checks

The camp test compares 238 screenshots in six playthroughs with edited names. The expected five images change on each of four routes where Monika keeps her default name. The custom Monika routes stay identical. The initial warning handler changed later army state. Seven single-byte delay instructions on the default warning restored agreement across all 19,700 army samples. Keep the failing version in [the regression tests](../tests/test_holly_monika.py).

The other recordings include 189 forest screenshots, 54,517 frames across eight item runs, 3,072 event lookups, 473,605 cursor probes and 27 reloads on three emulator cores. [Later enemy movement](larch.md) can depend on menu timing. Keep checking the first encounter, party, inventory, control and randomization code.

The [corrected costs and selectors](larch-levels.md), [throne room](laurel-palace.md) and [thirteen further spells](larch-strips.md) are separate trials. The uncorrected cost image altered Khalid’s route at tick 7,565. Keep the general transfer routine intact and restrict the revised upload to the list destination.

## Reproduction

Recheck the stored recordings with the first command. Use a new directory for a fresh capture.

```sh
python3 -B -m tools.laurel --recheck work/laurel/clean --stage
python3 -B -m tools.laurel --capture work/laurel/repeat
python3 -B -m unittest tests.test_laurel tests.test_holly_monika
```
