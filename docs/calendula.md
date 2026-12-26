# Calendula · The workshop and the rescue

[Paired captures](../work/calendula/index.html) · [Workshop](../work/calendula/beecfab8/orders/index.html) · [Battle](../work/calendula/beecfab8/battle/index.html) · [Results](../work/calendula/verified.json)

Private 8 MiB ExHiROM based on Flax. Apply the patch only to clean, unheadered Japanese v1.1. Physical tests remain deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Calendula-ExHiROM.sfc) | beecfab80bb908c1246ed76fbdf70664e56566822a22ba1119e16037175cdf19 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Calendula-ExHiROM.ips) | af6a50a16d10f2050ae116047d62d07e0214b211e44c355c539a1450c22b67e3 |

## Workshop

Scripts A71–A74 cover Steam records 27393, 27395, 27405, 27416, 27432 and 27443. The translated data starts at 75:A3F8 and adds 80 markers. The test pairs the complete build with a control that includes the same combat changes. The ordinary conversation is unchanged. Eight assisted visits cover two assignments and the two capacity redirects, once with normal input and once after waiting longer. The choice opens at 29,489 and control returns at 29,764 or 29,944. Two replies finish drawing one or two ticks later, before the same dismissal inputs. The same job flags, party and funds survive.

## Battle

[Graphics and timing details](daphne.md) describe the four Steam labels. The control includes the workshop changes. Its entire power-on field trace and all 60 captures match Flax. The complete build retains the same gameplay across all 169,771 ticks. In the recorded fights, 314 frames show new lettering. Cancel and return adds 481 changed frames. Both runs preserve the rest of each picture. Sub-frame timing differences during text drawing and residual graphics and stack bytes are expected. All six cold CPU checkpoints and eight cancellation checkpoints agree.

The first combined trial 21d4ccbc is rejected. A relative branch reached 131 bytes after timing adjustment, beyond the signed limit of 127. It skipped the fallback for two unrelated recruit requests. The accepted version uses a nearby copy of the original long jump and range-checks all four branches. It also narrows the Firespit extension to one tile, retaining the flame. The 111 targeted pairs include both recruit cases.

## Reproduction

Use `tools.calendula.build()` for the workshop-only control and full image. The same bytes must result when applying the workshop edits after the compact battle changes. Use `python3 -B -m tools.calendula_stage` to verify the recorded evidence and IPS reconstruction. Use `python3 -B -m tools.calendula_report` to rebuild the comparison page.
