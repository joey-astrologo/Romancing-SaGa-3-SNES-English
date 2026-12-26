# Lobelia · second combined trial

[Before and after](../work/lobelia/index.html) · [Timing comparisons](../work/lobelia/diagnosis/index.html) · [Spacing review](spacing-review.md)

Lobelia starts from private Iris a3443179 with the approved four-pixel laugh in the warehouse. It checks each layer against the image used to develop it, rejects overlaps and requires the same bytes in both build orders. Earlier playable files stay separate. Physical checks are deferred to a later milestone.

## Coverage

| Area | Change | Verification |
| --- | --- | --- |
| [Yarmouth](../work/kalmia/final/index.html) | 23 Steam records in 636 and 637, seven previously counted | The power-on route covers 33 English captures and the subsequent defeat. Seven alternate heroes use assisted voice selection. The warning also passed early and late presses. A winning path is still open. |
| [Government](hibiscus.md) | 26 visible records in 90F and 911–913 | 53 assisted comparisons covered 26 balances, 15 boundary inputs and 12 visits. The original calculation and input window remain intact. Help still contains Japanese. |
| [Mikhail’s battle commands](../work/jasmine/timed/index.html) | Staff of Vivacity, Crushing Blow, Power Heal, Staff Strike and Sunshine | The two recorded party orders cover the five commands, their selection and their return after Defend. Across 37,581 frames, 3,593 changes stay inside the command rows. |

The count increases from 668 to 710 distinct Steam field records and from 237 to 241 scripts with some English. Number formatting commands and battle labels stay outside those totals. The eight-opening audit still describes Cumin.

## Timing regression

The first trial f2a03e1d passed the individual scene tests but changed the first fight after the shop. Repeating the route with one addition at a time traced the failure to the shared number reader. The next trial 9ffdb831 changed an earlier palace call and missed the innkeeper. Both are retained as negative controls. The revised lookup leaves the palace name check intact and takes 132 master clocks on the ordinary inn path. The full 54,350-frame log, including every memory digest, matches Kalmia. The integrated route must pass before new compatibility recordings start.

## Local verification

The [integration checker](../tools/lobelia_stage.py) rebuilds the private ROM, compares all three replay sets and checks the IPS against the unheadered Japanese Rev 1 ROM. The fresh marker fixture covers the upper part of bank 55. It tests 12,288 boundary combinations across all 256 bank numbers in addition to the ordinary routing captures. Keep the preserved failed recordings when running the tests.

```sh
python3 -B -m unittest tests.test_lobelia tests.test_kalmia tests.test_hibiscus tests.test_jasmine
python3 -B -m tools.lobelia_stage --stage
python3 -B -m tools.lobelia_report
python3 -B -m tools.cumin_progress --report-only
```

The [tavern relocation](../work/fatima/index.html) remains excluded. The separate [additional command restores](../work/narcissus/lobelia/index.html) are tested on top of Lobelia and belong to a later build.
