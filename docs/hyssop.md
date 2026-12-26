# Hyssop · Monika’s wedding voyage

[Comparison](../work/hyssop/index.html) · [Verification](../work/hyssop/verified.json)

Private 8 MiB ExHiROM on Tamarind. Use the unheadered Japanese v1.1 with the IPS. Hardware checks remain deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Hyssop-ExHiROM.sfc) | ec788a418658d326db4aab2f1018beb5992408bd244e8ca4fa7f4bae309107c8 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Hyssop-ExHiROM.ips) | 633604200b3ab57ac82bf89fab7223b6322403c6a11abe44ce9986b6c75e82b1 |

## What changes

The voyage adds nine Steam records in six scripts. It completes earlier partial text in 4B5 and 4BA, retaining “Excuse me, Milady!” and “Whoa!” in the active copies. Julian’s report fits on one four-line page. This joins two Steam passages at their pause and keeps the original SFC button count. The repeat visit confirms that Julian remains reachable.

The comparison follows six routes from the same Monika checkpoint. The cumulative trial matches 16,330 field samples and all 23 screenshots from the isolated translation. The longer cargo line moves a map transition by 12 ticks. The controls, cash, random cursor and final party state agree. Only two lamps differ in the final frame. An additional test advances the prior page 12 ticks earlier and checks the original actor positions and animation.

## Review during polish

- Compare 48232 and 48240 with the SFC. Steam uses Milady in one and replaces a compliment to Monika with “The sea is so beautiful.” in the other. Both follow Steam here.
- The three automatic lines keep 37, 135 and 71 full-text ticks. Check the 37-tick interruption and the 135-tick wager for comfortable reading speed. The test counts visible refreshes, including the last complete frame before dismissal.

Run `python3 -B -m tools.hyssop_stage` to verify the retained evidence and the IPS round trip. Use `python3 -B -m tools.hyssop_report` for the comparison.
