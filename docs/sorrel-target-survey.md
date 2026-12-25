# Sorrel battle target survey

[Open the ten captured frames](../work/sorrel-targets/index.html) or [review all sampled matches](../work/sorrel-targets/survey.json). This study only reads the Sorrel AB trial `58a82016`. It leaves both the cartridge and the earlier gallery unchanged.

## Recommended next change

Translate **Caldawing, Archanoid and Helldiver** in the red enemy selection panel. All three fit their current frames in Bold and show up across 155 sampled pictures. Previous patches covered their attacking labels in a different panel. The selection reader at `C2:44DB` still enters `EA:4D80` and uses the two readers in [target_cedar.asm](../asm/target_cedar.asm) and [target_grove.asm](../asm/target_grove.asm). A future change should preserve those four existing translations and check the return clocks of every fallback.

| Steam name | Local slot | SFC text | Bold width | Sampled width | Thomas | Khalid |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Caldawing | enemies 223 | FD:1178 | 53 | 106 | 45 | 42 |
| Archanoid | enemies 192 | FD:1080 | 53 | 90 | 27 | 21 |
| Helldiver | enemies 208 | FD:1100 | 47 | 90 | 20 | 0 |
| Fleuret | items 48 | FD:0400 | 39 | 66 | 20 | 0 |
| Evil Ogre | enemies 31 | FD:0B78 | 49 | 34 | 0 | 19 |

Widths are in pixels. The sampled width is the inside strip inspected for the Japanese lettering. It is an estimate of space available, pending an actual English rendering. Evil Ogre would need more space. Fleuret is Monika’s blue command panel. Its item text is present in the source database, but the active reader pointer has already moved on by the time the pictures are visible. It needs a separate command trace.

The palace defeat message matches Steam `final_battle` row 1. The three captures show the name and phrase appearing in stages. This replay resolves the last attacker to Mikhail. A translation should resolve that actor dynamically, including a custom name if present. The second line measures 102 pixels in Bold.

## Evidence and limits

The two cold controller replays sampled the selected [combat windows](../tools/rosemary_battle_probe.py) at 25-frame intervals, yielding 2,914 Thomas and 1,200 Khalid pictures. Many pictures can cover one turn. A zero means the sample found no exact match. Brief messages and other panel positions can escape detection.

The verifier checks each recorded screenshot digest and a pinned frame ledger per route. For each candidate label it checks the reference ink and dark outline positions plus the exact number of white pixels in the sampled rectangle. The background remains visible through those panels. All enemy matches also require the corresponding FD text pointer at WRAM `$09AA` and target origin `$0105` at `$097E`. Local Steam slots must agree with the original Japanese text and raw bytes on the cartridge. The palace dialogue frames must agree with the independently recorded complete boss replay.

Run `python3 -B -m unittest tests.test_sorrel_target_survey` to recheck existing evidence. For a fresh local capture with the same pinned cartridge and local Steam database, run the following in the project root. This regenerates the survey files in `work/sorrel-targets`.

```python
from tools import sorrel_target_survey as survey
for hero in ('thomas','khalid'):
    survey.capture(hero)
survey.survey(write=True)
```
