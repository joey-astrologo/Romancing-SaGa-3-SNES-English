# Geranium · A song in the dark

[Before and after](../work/geranium/index.html) · [Verification data](../work/geranium/verified.json)

Private 8 MiB ExHiROM on Fuchsia. Use the unheadered Japanese v1.1 ROM with the IPS. Hardware validation remains deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Geranium-ExHiROM.sfc) | c95ce86d631e410b9e429c4b5210ccdad26701e1d11dfa536c3b257e51439b20 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Geranium-ExHiROM.ips) | b8f64cc8275987cf1a4d5e9f07730a3fae211ce9a5323cd6a99e2b90aa3ae007 |

## Godwin’s cave

[The bard](../work/geranium/index.html#bard) adds 14 Steam records in 4A2–4A4, 4A9 and 8BD. The two longer introductions use one extra press each. The four-line lower window preserves the 66-tick hold when the bard addresses the pair. Julian reaches both the blocked exit and the bard from the cave checkpoint. The routes for Monika and for both heroes use assisted flags. Julian stays on screen.

[The seven original comparisons](../work/larkspur-cave/f78965a1/index.html) check the lettering and highlights, both song choices, declining, B and the exit warning. The combined cartridge matches the isolated English trial for 15,582 samples and all 48 screenshots. The tests follow the handoffs to 8BF and 8C1. The songs themselves remain outside this batch.

## Pidona

[Dream chest comparisons](../work/geranium/c95ce86d/chest/index.html) show the two item variants of Steam record 67844 in 56C. Thomas walks to the original treasure chest through a redirected doorway. The tests vary the story stage, inventory and voice. All 24 paired visits resume movement at 140,416. The receipts finish drawing 8–15 ticks later and the same A press works. The five full-bag and stack-limit refusals preserve the inventory. The Silver Glove and shared refusal messages still use the original Japanese scripts.

The last image in two Thomas visits and one Mikhail visit shows the other fireplace frame. The verifier compares the exact 12 × 7 crops and requires the rest of the screen to match. Gameplay state matches across 24,672 samples per side.

Run `python3 -B -m tools.geranium_stage` to validate the retained data and rebuild the IPS in memory. Run `python3 -B -m tools.geranium_report` to regenerate the gallery.
