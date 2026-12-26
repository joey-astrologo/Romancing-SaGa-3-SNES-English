# Chamomile · Both routes to Faros

[Comparison](../work/chamomile/index.html) · [Verification](../work/chamomile/verified.json)

Private 8 MiB ExHiROM on Pomelo. Use the IPS with an unheadered Japanese v1.1 ROM.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Chamomile-ExHiROM.sfc) | dd28897e4d20d2687267b93ab532cc4d3ad7496b6565e1ab677321353cb64a77 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Chamomile-ExHiROM.ips) | 2a0fa44cca7503d8e530a0e558ad285d082ea96d4d2c6cb7d8cd48c886a43b94 |

The [two solo warnings](../work/larkspur-warning/354cbe04/index.html) cover scripts 4BC and 4BD. Both advance with the original inputs and return to the same floor. Renaming the player Luna leaves the other passenger’s name unchanged. Monika starts from the earlier cave fixture.

The [landings](../work/larkspur-shipwreck/217742a4/index.html) cover 4C0 and 4C1. The first keeps four previous English passages and adds five. The second adds two. The test fixture sets party HP to 999 and enemy HP to 1 at the first battle turn. It tests dialogue after the fight. It supplies no evidence for normal battle difficulty.

Use `python3 -B -m tools.chamomile_stage` for the combined checks and `python3 -B -m tools.chamomile_report` for the gallery. The focused regressions are in tests/test_larkspur_warning.py and tests/test_larkspur_shipwreck.py.
