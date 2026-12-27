# Fig · treasure and locked doors

[Compare 30 pairs](../work/fig/index.html#scenes) · [Checks](../work/fig/verified.json) · [Speed](../work/cumin/progress.html#pace)

The 11 scripts cover 64 English variants from 12 Steam records. Four records already had credit for the specific Silver Glove scene. The new general messages apply to the live item and amount. The earlier Silver Glove event remains intact.

## Reader

[The FD extension](../asm/hoard.asm) replaces four bytes of Zweig’s rejection path at 75:F61E. The existing purchase path keeps its original address and instructions. The extension checks the bank, end and cursor of the active script. Bank 48 uses the existing decimal routine for six money branches. Bank 56 selects one of three item forms from the live EF01 slot. The letter counter uses Y and the script cursor returns to FD until the name ends. No extra save or work RAM is allocated.

Keep bank 49 reserved at 9000–9423 for pointers and bounds, 9500–979F for code, A500–AC7F and C500–CF3F for names. The [compiler](../tools/hoard.py) checks the Japanese originals, their role helpers, the control boundaries, line sizes and the storage locations. The [Mesen probe](../tools/hoard_probe.py) exercises 14,062 CPU cases on a disposable reset harness including all inventory names, the empty FF sentinel, decimal thresholds, earlier prices and invalid callers. All fixture edits stay outside the published image.

## Comparisons

Assisted Mesen scenes run from the opening room. They include the item and amount routines, Willguard success and refusal, the cave’s 50 aurums and both locked-door lines. The first layout kept the small window and split Dragon Scale Shield. The final version selects the wide window for items and cash. Door text keeps the small window. All 22,393 expected text pixels matched. Completion ranged from five frames earlier to 24 later. The inventory and money snapshots, 256 quest bytes, awards, handoffs and pause counts matched Plum.

Check the real treasure maps in Phase 7. The 1 and 65,536 aurum samples are artificial limits. Review the [wording](editorial.md) and [line breaks](spacing-review.md) with the surrounding scenes. The separate tournament and dream item trials remain outside Fig.
