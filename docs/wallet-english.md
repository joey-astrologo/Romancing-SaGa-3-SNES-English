# Victory payments in Rowan

[Before and after gallery](../work/rowan4/wallet/index.html) · [15-case report](../work/rowan4/wallet/report.json) · [Earlier threshold checks](wallet-rowan.md)

The game now displays the correct ordinary payment and an English warning when an award exceeds the remaining room in the wallet. With 9,925 aurums and an award of 76, the player keeps 75 and ends with 10,000. The message uses the offered amount. Both cartridges add exactly the same amount in every tested case.

Steam system message 341 supplies the two lines below. The amount takes the singular “aurum” only for 1.

> You receive 76 aurums,  
> but could not carry all of them.

The present “receive” and past “could” follow the Steam source. Keep the tense pairing on the late English review list.

## Payment and display

The [fixture](../tests/mesen/wallet_english.lua) reads the native decimal bytes through the pointer at 7E:09AA before either draw. The count is at 7E:091A. The native routine always ends the number at 7E:09D8. The earlier ordinary reader started at 09D7, which works for two digits. A real one-aurum payment could display [0 aurums](../work/rowan4/wallet/control/ordinary-1/12455.png). The [corrected reader](../tools/reward_rowan.py) reads back from the units digit and uses that same address for the singular check. Tests that install digits after formatting isolate the renderer and cannot establish this behavior.

The [overflow renderer](../asm/wallet_english.asm) changes two four-byte calls at C2:CFAA and C2:CFBD. It leaves the comparison at C2:E1BA, both balance writes and the native decimal formatter intact. The game limits the award to 1,000 at C2:E220. The first wrapper checks the original label, row, column and text width. It uses a shortened temporary draw to preserve the timing of the original routine, restores the draw settings, clears the first line up to its right border and reuses the shared Bold digits at FF:F761. It shifts the number past “You receive” and draws the appropriate currency ending. The second wrapper keeps the original draw, replaces both halves of the row and repairs the left edge. Neither hook needs permanent RAM.

The [builder](../tools/wallet_english.py) requires the corrected ordinary reader first. It checks the borrowed tiles, the table of widths and the existing source bytes. It places 585 bytes of code, 672 bytes of second-line graphics and 128 bytes of endings across 34 new spans. It leaves the first FF of each run intact. The two call sites bring the total to 1,393 bytes. The wallet component reads assets in EF and writes no bytes there. All spans avoid the [battle graphics directory and streams](sprite-streams.md), including the trial allocation that broke Julian's first encounter. The integrated build restores the older damaged streams too.

The combined cartridge next [relocates six fragments](../tools/rowan_wallet_relay.py) away from native tables and graphics. A run of FF bytes can represent real data. The combined checks require the original battle tables, both bytes of the FE:675B terminator, and the original EE tile bank. See the [native data audit](rowan-audit.md) for the exact extents. The earlier wallet module still reconstructs the historical experiment for comparison. Use the combined build for play.

| Original source | Combined destination | Bytes |
| --- | --- | ---: |
| FE:38D7 | E1:7F66 | 66 |
| FE:3E07 | ED:5B8C | 68 |
| FE:9598 | ED:5BD0 | 41 |
| FE:675C | ED:5F2F | 40 |
| EE:3751 | D3:FD19 | 50 |
| EE:37E2 | E5:FCDD | 40 |

## Observed results

The assisted Abyssal Naga checkpoint begins at frame 12404. Both cartridges start with 100 aurums and the game generates 76. At C2:E1A2 the existing [wallet fixture](../tests/mesen/wallet_rowan.lua) substitutes a starting wallet or offered amount only if the case needs it. The tests leave the bank, digit count, decimal buffer, branch choice and final balance to the game.

| Start | Offered | Added | Rowan result |
| ---: | ---: | ---: | --- |
| 100 | 76 | 76 | [Unmodified case](../work/rowan4/wallet/trial/ordinary/12455.png) |
| 9,923 | 76 | 76 | [One below the limit](../work/rowan4/wallet/trial/below/12455.png) |
| 9,924 | 76 | 76 | [Exactly full](../work/rowan4/wallet/trial/exact/12455.png) |
| 9,925 | 76 | 75 | [One lost](../work/rowan4/wallet/trial/over/12455.png) |
| 9,999 | 76 | 1 | [One retained](../work/rowan4/wallet/trial/one-left/12455.png) |
| 10,000 | 76 | 0 | [Full](../work/rowan4/wallet/trial/full/12455.png) |
| 10,000 | 0 | 0 | [No payment window](../work/rowan4/wallet/trial/zero/12440.png) |
| 100 | 1, 8, 101 or 1,000 | Full award | [1](../work/rowan4/wallet/trial/ordinary-1/12455.png) · [8](../work/rowan4/wallet/trial/ordinary-8/12455.png) · [101](../work/rowan4/wallet/trial/ordinary-101/12455.png) · [1,000](../work/rowan4/wallet/trial/ordinary-1000/12455.png) |
| 10,000 | 1, 8, 101 or 1,000 | 0 | [1](../work/rowan4/wallet/trial/full-1/12455.png) · [8](../work/rowan4/wallet/trial/full-8/12455.png) · [101](../work/rowan4/wallet/trial/full-101/12455.png) · [1,000](../work/rowan4/wallet/trial/full-1000/12455.png) |

All 15 pairs from Hazel `7f851916…` and Rowan `8f3339f3…` matched for the wallet, bank, draw entry and exit frames and sampled register values at every hook. Positive payments returned at frame 12461. Zero exited at 12432. The one-digit overflow rows drew at 12439–12441 and 12441–12443. Two digits drew at 12439–12442 and 12442–12443. Three and four digits drew at 12440–12442 and 12442–12444. Elapsed master clocks can differ within a frame. The result applies to this input schedule on Mesen.

The verifier rebuilds both English rows using the approved font and compares the staged data, the upload to VRAM, the ink and outline pixels, the adjacent screen and the earlier WP increase. It compares all work RAM at the input, return and sampled frames, and all VRAM at 12423, the display frame, 12466 and 12480. Outside the payment graphics it pins two sources of transient variation.

* The inactive stack at 7E:1F33–1F45 retains scratch data after the call. Each differing sample has a fixed 19-byte expectation for both sides.
* FE:A03C and FE:A04C fetch the stacked interrupt return address, saved to 7E:09FA–FC. The sampled addresses are FE:C16C, FE:C16E and FE:C170, the load, bit test and branch in one wait loop. The verifier checks the instructions and the full address at every sample. A different return target fails.

The no-payment case also checks the exact master clock and all register samples. After the return at 12432, the restored FE:9FB7 list terminator shortens four searches. Two later samples now catch different instructions of the C6 audio port transfer. At frame 12468 the stack pointer changes from 1F62 to 1F64. At 12471 A changes from 68AC to 6812. The comparison pins both values, every other register and the unchanged timestamps. The [lookup trace](rowan-audit.md#live-list-search) verifies the earlier exit.

## Reproduction

The 30 serial Mesen runs reuse the original [pre-payment checkpoint](wallet-rowan.md#reproduction). Use a new output folder for new captures. Rechecking recorded evidence needs no emulator.

```sh
python3 -B -m unittest tests.test_wallet_rowan tests.test_wallet_english tests.test_sprite_streams
python3 -B - <<'PY'
from tools import regression as r, rowan_wallet_relay as wallet
base=(r.WORK/"hazel2/test.sfc").read_bytes()
trial=(r.WORK/"rowan4/test.sfc").read_bytes()
root=r.WORK/"rowan4/wallet"
# For fresh captures, set root to an unused folder and run wallet.replay(root,base,trial).
report=wallet.verify(root,base,trial)
print(report["trial"],len(report["cases"]),wallet.gallery(root))
PY
```
