# Mimosa · Company setup and defense

[Comparison and directory](../work/mimosa/index.html) · [Evidence](../work/mimosa/verified.json) · [Tests](../work/mimosa/tests.log)

The [compiler](../tools/trade_setup.py) starts from Wisteria. Reserve C4:4BDE for the question prefix, the edits in C4:BD93–BDBD, and the bank 6C ranges returned by layout. The [title routine](../asm/trade_setup.asm) keeps the original town, hero, choice index and assistant input. The [defense adjustment](../asm/trade_defense.asm) at 6C:98A0 moves the first row down one scanline and the third up one. It distinguishes the town reader’s saved processor flags from the message stack. The trial exposed clipped capitals and a shortened descender. Both revised rows match Bold pixel for pixel.

## Business inventory

Of 536 slots, 467 use the English pointer directory. A further 42 use earlier menu, prompt, negotiation and resistance code or the intentional blank suffix. Message 0 supplies the currency icon. Eight superseded entries cover the three magnitude units, town count, rank ending and three particles. The remaining 18 have no source content. The [checks](../tools/trade_setup_check.py) compare inherited pointers and payloads, the new writes, source data, town and name widths, and both auction templates. Nineteen shorthand entries have provisional labels in the [editing list](editorial.md).

The [audit](../tests/mesen/trade_audit.lua) samples seven routes. In these captures the only native text loads with nonzero lengths were the currency and unit preload, the currency itself and a blank property record. The game still loads four symbols from FD:7D00–7D07. C4:7352 selects offset zero. In the defense capture the left and right bid readers used that offset 46 and 70 times. Their eleven copied words contain three blanks and eight number tiles. The currency tile follows them. Magnitude symbols do not appear in either copied template.

## Limits of the evidence

The [setup fixture](../tests/mesen/trade_setup.lua) starts from an assisted Pidona visit. One trial supplies eight W’s. All fourteen settings, wraparound, leaving setup, declining the offer, returning from assistant selection and reaching the new company board have paired traces. The first setup question appeared one tick earlier in the initial trial. The input sequence and choices agree. The checks omit an unused auction scratch field outside bidding.

Defense sets the previous purchase win flag and a challenge by Messana Caravan. The game handles the warning, property panel and following bid. The comparison includes all eight state fields in this run. The sample stops during funding. Natural wins, event frequency, later challenges, placeholder visibility and a complete business playthrough remain for Phase 7.

Run `python3 -B -m tools.mimosa` to recheck and stage the private pair. For fresh recordings use tools.trade_setup.capture on both builds for ROUTES and audit on Mimosa for AUDIT in separate empty capture directories.
